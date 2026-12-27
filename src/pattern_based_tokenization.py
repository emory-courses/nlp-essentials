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

from src.word_based_tokenization import tokenize_word

WORD_PATTERN = '|'.join([
    r"'[sS]\b",
    r'\[\d+\]',
    r'\d+,\d+',
    r'U\.S\.',
    r'\w+&\w+',
    r'\w+',
    r'[^\w\s]'
])


def find_matches(text: str, patterns: list[str]):
    print('text:', text)
    for pattern in patterns: print(f'{pattern:<12} {re.findall(pattern, text)}')


def diff(a: list[str], b: list[str]) -> tuple[list[str], list[str]]:
    a, b = Counter(a), Counter(b)
    return list(a - b), list(b - a)


def tokenize_pattern(text: str) -> list[str]:
    return re.findall(WORD_PATTERN, text)


# Contractions
WORD_PATTERN = '|'.join([
    r"\w+(?=n't\b)",
    r"n't\b",
    r"'(?:[dm]|ll|re|ve)\b",
    WORD_PATTERN
])


if __name__ == '__main__':
    # Regular Expressions
    find_matches('5 cats, 65 dogs', [r'cat', r'[sdmt]', r'[^sdmt]', r'\d', r'\w', r'\s', r'\W', r'[^\w\s]'])
    find_matches('UTSA, U.S. [5]', [r'U.S.', r'U\.S\.', r'[5]', r'\[5\]'])
    find_matches('5 cats, 65 dogs, 1 cat', [r'\d', r'\d+', r'cats', r'cats?', r' ?\w+'])
    find_matches('h, ha, haaa', [r'ha?', r'ha+', r'ha*'])
    find_matches('R&D', [r'\w+|\w+&\w+', r'\w+&\w+|\w+'])
    find_matches("it's, wasn't, we'll", [r"'[st]|ll", r"'(?:[st]|ll)", r"'([st]|ll)"])
    find_matches('haha, ha', [r'ha+', r'(?:ha)+'])
    find_matches('this is', [r'is', r'\bis\b'])
    find_matches('cats, cat', [r'cat', r'cat(?=s)', r'cat(?!s)', r'cats'])

    # Words and Punctuation Marks
    with open('dat/emory-wiki.txt') as fin:
        text = fin.read()

    pattern_tokens = re.findall(r'\w+|[^\w\s]', text)
    print(f'{len(pattern_tokens)} tokens')

    word_tokens = tokenize_word('dat/emory-wiki.txt')
    more_pattern, more_word = diff(pattern_tokens, word_tokens)
    print('more in pattern:', more_pattern)
    print('more in word:', more_word)

    # Special Cases
    pattern_tokens = tokenize_pattern(text)
    more_pattern, more_word = diff(pattern_tokens, word_tokens)
    print(f'{len(pattern_tokens)} tokens')
    print('more in pattern:', more_pattern)
    print('more in word:', more_word)
    print('same order:', pattern_tokens == word_tokens)

    # Contractions
    print(tokenize_pattern("I'm sure they'll say it's late, but we don't mind and won't leave."))
    print('article unchanged:', tokenize_pattern(text) == word_tokens)
