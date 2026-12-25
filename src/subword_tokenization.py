# ========================================================================
# Copyright 2027 Emory University
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ========================================================================

__author__ = 'Jinho D. Choi'

import re
from collections import Counter

from src.pattern_based_tokenization import tokenize_pattern

CHUNK_PATTERN = '|'.join([
    r"'(?:[sdmt]|ll|ve|re)",
    r' ?[^\W\d_]+',
    r' ?\d+',
    r' ?(?:[^\s\w]|_)+',
    r'\s+(?!\S)',
    r'\s+'
])


def pre_tokenize(text: str) -> list[str]:
    return re.findall(CHUNK_PATTERN, text)


def to_bytes(chunk: str) -> list[bytes]:
    return [bytes([b]) for b in chunk.encode()]


def merge(tokens: list[bytes], pair: tuple[bytes, bytes]) -> list[bytes]:
    merged = []
    for token in tokens:
        if merged and (merged[-1], token) == pair: merged[-1] += token
        else: merged.append(token)
    return merged


def train(text: str, n: int) -> list[tuple[bytes, bytes]]:
    counts = Counter(pre_tokenize(text))
    chunks = {chunk: to_bytes(chunk) for chunk in counts}
    merges = []

    for _ in range(n):
        pairs = Counter()
        for chunk, tokens in chunks.items():
            for pair in zip(tokens, tokens[1:]):
                pairs[pair] += counts[chunk]
        if not pairs: break

        best = max(pairs, key=pairs.get)
        merges.append(best)
        chunks = {chunk: merge(tokens, best) for chunk, tokens in chunks.items()}

    return merges


def encode(text: str, merges: list[tuple[bytes, bytes]]) -> list[bytes]:
    result = []
    for chunk in pre_tokenize(text):
        tokens = to_bytes(chunk)
        for pair in merges:
            tokens = merge(tokens, pair)
        result.extend(tokens)
    return result


def decode(tokens: list[bytes]) -> str:
    return b''.join(tokens).decode()


if __name__ == '__main__':
    # Text Chunks
    with open('dat/emory-wiki.txt') as fin:
        text = fin.read()

    print(text[:70])
    print(' '.join(tokenize_pattern(text)[:12]))

    sentence = "The students' idea wasn't bad: 25 votes!"
    print(pre_tokenize(sentence))
    print(pre_tokenize('def f(x):\n    return x'))
    print(''.join(pre_tokenize(text)) == text)

    # Text as Bytes
    print(to_bytes('low'))
    print(to_bytes('é'))
    print(to_bytes('한'))

    # Merges
    merges = train('low low lower lowest new newer newest', 8)
    for a, b in merges: print(a, '+', b, '=', a + b)

    # New Text
    print(encode('slower', merges))
    print(decode(encode('slower', merges)))

    # A Longer Text
    with open('dat/chronicles_of_narnia.txt') as fin:
        merges = train(fin.read(), 500)

    print([a + b for a, b in merges[:10]])
    print(encode('The students brainstormed trailblazing ideas.', merges))
    print(encode('학생', merges))

    sentence = 'The students brainstormed trailblazing ideas.'
    for n in [0, 10, 100, 500]: print(n, len(encode(sentence, merges[:n])))

    # Morphemes and Subwords
    for word in [' walking', ' tallest', ' slowly', ' centers']: print(f'{word:>8} ->', [token.decode() for token in encode(word, merges)])

    # Morphologically Rich Languages
    with open('dat/udhr/korean.txt') as fin:
        korean_merges = train(fin.read(), 300)

    for word in [' 국가는', ' 국가들의', ' 자유가', ' 자유를', ' 권리와', ' 권리를']: print(word, '->', [token.decode() for token in encode(word, korean_merges)])
