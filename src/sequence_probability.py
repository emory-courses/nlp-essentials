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
import math

from src.ngram_models import BOOKS, Bigram, bigram_estimation, read_paragraphs

INIT = '[INIT]'


def add_init(paragraphs: list[list[str]]) -> list[list[str]]:
    return [[INIT] + words for words in paragraphs]


def sequence_probability(bigrams: Bigram, words: list[str]) -> float:
    total = 0.0
    for prev, curr in zip([INIT] + words, words):
        prob = bigrams.get(prev, {}).get(curr, 0)
        if prob == 0: return -math.inf
        total += math.log(prob)
    return total


if __name__ == '__main__':
    training = read_paragraphs(BOOKS[:6])

    # Initial Words
    bigrams = bigram_estimation(add_init(training))
    print(f"P(The | [INIT]) = {bigrams[INIT]['The']:.4f}")
    print(f"P(the | [INIT]) = {bigrams[INIT].get('the', 0):.4f}")

    # Log Probabilities
    print(0.01 ** 100, 0.01 ** 200)
    print(math.log(0.01) * 200)
    for sentence in ['Suddenly they heard a scream .', 'Suddenly a scream they heard .']:
        print(f'{sequence_probability(bigrams, sentence.split()):>7.2f} {sentence}')

    # Unseen Pairs
    sentence = 'Polychrome looked at him wonderingly .'.split()
    for prev, curr in zip([INIT] + sentence, sentence):
        print(f'P({curr} | {prev}) = {bigrams[prev].get(curr, 0):.4f}')
    test = read_paragraphs(BOOKS[6:])
    zeros = sum(sequence_probability(bigrams, words) == -math.inf for words in test)
    print(f'{zeros} of {len(test)} paragraphs have probability 0')
