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

from src.word_based_tokenization import DELIMS, tokenize_word

PARTS = [
    r"'s\b",
    r'\[\d+\]',
    r'\d+,\d+',
    r'U\.S\.',
    r'\w+&\w+',
    r'\w+',
    r'[^\w\s]'
]
WORD_PATTERN = '|'.join(PARTS)
PATTERN = r"'(?:[sdmt]|ll|ve|re)| ?[^\W\d_]+| ?\d+| ?(?:[^\s\w]|_)+|\s+(?!\S)|\s+"


def find_missing(tokens: list[str], correct: list[str]) -> list[str]:
    return list(Counter(correct) - Counter(tokens))


def pre_tokenize(text: str) -> list[str]:
    return re.findall(PATTERN, text)


if __name__ == '__main__':
    # Regular Expressions
    with open('dat/emory-wiki.txt') as fin:
        text = fin.read()
    correct = tokenize_word('dat/emory-wiki.txt', DELIMS)

    for pattern in [r'\w+', r'\w+|[^\w\s]']:
        tokens = re.findall(pattern, text)
        print(f'{pattern}: {len(tokens)} tokens')
        print(find_missing(tokens, correct), end='\n\n')

    # Special Cases
    for i in reversed(range(6)):
        tokens = re.findall('|'.join(PARTS[i:]), text)
        print(f'{PARTS[i]:>8}: {len(tokens)} tokens, missing types: {len(find_missing(tokens, correct))}')
    print()

    tokens = re.findall(WORD_PATTERN, text)
    print(tokens == correct)

    # Text Chunks
    print(text[:62])
    print(''.join(tokens)[:54])

    sentence = "The students' idea wasn't bad: 25 votes!"
    print(pre_tokenize(sentence))
    print(pre_tokenize('def f(x):\n    return x'))
    print(''.join(pre_tokenize(text)) == text)
