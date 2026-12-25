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

import string
from collections import Counter


def delimit(word: str) -> list[str]:
    tokens = ['']
    for c in word:
        if c in string.punctuation: tokens.extend([c, ''])
        else: tokens[-1] += c
    return [token for token in tokens if token]


def count_joined(tokens: list[str]) -> int:
    match tokens:
        case ["'", 's' | 'S', *_]: return 2
        case ['[', n, ']', *_] if n.isnumeric(): return 3
        case [m, ',', n, *_] if m.isnumeric() and n.isnumeric(): return 3
        case ['U', '.', 'S', '.', *_]: return 4
        case [m, '&', n, *_] if m.isalpha() and n.isalpha(): return 3
        case _: return 1


def postprocess(tokens: list[str]) -> list[str]:
    i, new_tokens = 0, []

    while i < len(tokens):
        n = count_joined(tokens[i:])
        new_tokens.append(''.join(tokens[i:i + n]))
        i += n

    return new_tokens


def tokenize_word(path: str) -> list[str]:
    with open(path) as fin:
        words = fin.read().split()
    return [token for word in words for token in postprocess(delimit(word))]


if __name__ == '__main__':
    # Whitespace
    with open('dat/emory-wiki.txt') as fin:
        words = fin.read().split()

    counts = Counter(words)
    print(f'{len(words)} tokens, {len(counts)} types')
    print(counts.most_common(5))
    print(counts.most_common()[-5:])

    # Delimiters
    tokens = [token for word in words for token in delimit(word)]
    counts = Counter(tokens)
    print(f'{len(tokens)} tokens, {len(counts)} types')
    print(counts.most_common()[-10:])

    examples = ["Department's", 'activity"[26]', 'centers.[21][22]', '149,000', 'U.S.', '(R&D)']
    for word in examples: print(f'{word:<17}', delimit(word))

    # Special Cases
    for word in examples: print(f'{word:<17}', postprocess(delimit(word)))

    tokens = tokenize_word('dat/emory-wiki.txt')
    counts = Counter(tokens)
    print(f'{len(tokens)} tokens, {len(counts)} types')
    print([token for token in counts if not token.isalpha()])
