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

from src.morpheme_based_tokenization import analyze, get_lexica, tokenize_morph
from src.pattern_based_tokenization import tokenize_pattern

CHUNK_PATTERNS = [
    r"'(?:[sdmt]|ll|ve|re)",
    r' ?[^\W\d_]+',
    r' ?\d+',
    r' ?(?:[^\s\w]|_)+',
    r'\s+(?!\S)',
    r'\s+'
]


def pre_tokenize(text: str) -> list[str]:
    return re.findall('|'.join(CHUNK_PATTERNS), text)


def to_bytes(chunk: str) -> list[bytes]:
    return [bytes([b]) for b in chunk.encode()]


def merge(tokens: list[bytes], pair: tuple[bytes, bytes]) -> list[bytes]:
    merged = []
    for token in tokens:
        if merged and (merged[-1], token) == pair: merged[-1] += token
        else: merged.append(token)
    return merged


def train(chunks: list[str], n: int) -> list[tuple[bytes, bytes]]:
    counts = Counter(chunks)
    splits = {chunk: to_bytes(chunk) for chunk in counts}
    merges = []

    for _ in range(n):
        pairs = Counter()
        for chunk, tokens in splits.items():
            for pair in zip(tokens, tokens[1:]):
                pairs[pair] += counts[chunk]
        if not pairs: break

        best = max(pairs, key=pairs.get)
        merges.append(best)
        splits = {chunk: merge(tokens, best) for chunk, tokens in splits.items()}

    return merges


def tokenize_bpe(merges: list[tuple[bytes, bytes]], text: str) -> list[bytes]:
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
    # Pre-tokenization
    tokens = tokenize_pattern('Atlanta, Georgia.')
    print(tokens)
    print(' '.join(tokens))

    example = "It's 25   cats,\nnot dogs!"
    for n in range(1, 7): print(n, re.findall('|'.join(CHUNK_PATTERNS[:n]), example))

    with open('dat/emory-wiki.txt') as fin:
        text = fin.read()
    print(''.join(pre_tokenize(text)) == text)

    # Byte Pair Encoding
    print(to_bytes(' is'))
    print(to_bytes('é'))
    print(to_bytes('한'))

    chunks = pre_tokenize(text)
    splits = [to_bytes(chunk) for chunk in chunks]
    pairs = Counter(pair for tokens in splits for pair in zip(tokens, tokens[1:]))

    for (a, b), count in pairs.most_common(7): print(f'{(a + b).decode()!r}: {count}')

    merges = train(chunks, 100)
    for a, b in merges[:10]: print(f'{a.decode()!r} + {b.decode()!r} = {(a + b).decode()!r}')

    learned = [(a + b).decode() for a, b in merges]
    print('\nlongest:', sorted(learned, key=len, reverse=True)[:10])

    # BPE Tokenizer
    tokens = to_bytes(' researcher')
    print('bytes:   ', [token.decode() for token in tokens])
    for i, pair in enumerate(merges, 1):
        merged = merge(tokens, pair)
        if merged != tokens: print(f'merge {i:>2}:', [token.decode() for token in merged])
        tokens = merged

    tokens = tokenize_bpe(merges, 'Emory is researching health in the United States.')
    print([token.decode() for token in tokens])
    print(decode(tokens))

    # Morphemes vs. Subwords
    lexica = get_lexica()
    print(f"{'word':<13} {'morphemes':<19} subwords")
    for word in ['leading', 'founded', 'centers', 'universities', 'national', 'international']:
        print(f"{word:<13} {str(analyze(lexica, word)):<19} {[token.decode() for token in tokenize_bpe(merges, ' ' + word)]}")

    morphs = tokenize_morph(lexica, text)
    subwords = tokenize_bpe(merges, text)

    for name, tokens in [('morphemes', morphs), ('subwords', subwords)]:
        print(f'{name:>9}: {len(tokens):>4} tokens, {len(set(tokens))} types')
