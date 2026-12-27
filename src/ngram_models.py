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
from collections import Counter, defaultdict
from pathlib import Path
from typing import TypeAlias

from src.pattern_based_tokenization import tokenize_pattern

Unigram: TypeAlias = dict[str, float]
Bigram: TypeAlias = dict[str, Unigram]

BOOKS = sorted(Path('dat/oz').glob('*.txt'))


def read_paragraphs(paths: list[Path]) -> list[list[str]]:
    paragraphs = []
    for path in paths:
        with open(path) as fin:
            paragraphs += [tokenize_pattern(line) for line in fin if line.strip()]
    return paragraphs


def unigram_count(paragraphs: list[list[str]]) -> Counter[str]:
    return Counter(word for words in paragraphs for word in words)


def unigram_estimation(paragraphs: list[list[str]]) -> Unigram:
    counts = unigram_count(paragraphs)
    total = counts.total()
    return {word: count / total for word, count in counts.items()}


def top(probs: Unigram, n: int) -> list[tuple[str, float]]:
    return sorted(probs.items(), key=lambda item: item[1], reverse=True)[:n]


def bigram_count(paragraphs: list[list[str]]) -> dict[str, Counter[str]]:
    counts = defaultdict(Counter)
    for words in paragraphs:
        for prev, curr in zip(words, words[1:]):
            counts[prev][curr] += 1
    return counts


def bigram_estimation(paragraphs: list[list[str]]) -> Bigram:
    bigrams = {}
    for prev, counter in bigram_count(paragraphs).items():
        total = counter.total()
        bigrams[prev] = {curr: count / total for curr, count in counter.items()}
    return bigrams


def get_ngrams(paragraphs: list[list[str]], n: int) -> list[tuple[str, ...]]:
    return [tuple(words[i:i + n]) for words in paragraphs for i in range(len(words) - n + 1)]


if __name__ == '__main__':
    # Training Text
    training = read_paragraphs(BOOKS[:6])
    print('paragraphs:', len(training))
    print(training[600])

    # Unigram Models
    unigrams = unigram_estimation(training)
    for word, prob in top(unigrams, 5): print(f'{word:>4} {prob:.4f}')
    names = {word: prob for word, prob in unigrams.items() if word[0].isupper() and word.lower() not in unigrams}
    for word, prob in top(names, 8): print(f'{word:>8} {prob:.4f}')

    # Bigram Models
    bigrams = bigram_estimation(training)
    for prev in ['said', 'the', 'Emerald']:
        print(f'after "{prev}":')
        for curr, prob in top(bigrams[prev], 6): print(f'{curr:>9} {prob:.3f}')
        print()

    # Longer Contexts
    test = read_paragraphs(BOOKS[6:])
    for n in range(1, 6):
        seen = set(get_ngrams(training, n))
        ngrams = get_ngrams(test, n)
        unseen = sum(ngram not in seen for ngram in ngrams)
        print(f'{n}-grams: {unseen / len(ngrams):>4.0%} unseen')
