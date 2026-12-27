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
    print(f"P(The | [INIT]): {bigrams[INIT]['The']:.4f}")
    print(f"P(the | [INIT]): {bigrams[INIT].get('the', 0):.4f}")

    # Log Probabilities
    print('product of 100 words:    ', 0.01 ** 100)
    print('product of 200 words:    ', 0.01 ** 200)
    print('sum of logs of 200 words:', math.log(0.01) * 200)
    for sentence in ['Suddenly they heard a scream .', 'Suddenly a scream they heard .']:
        print(f'log probability {sequence_probability(bigrams, sentence.split()):>6.2f}: {sentence}')

    sentence = 'Polychrome looked at him wonderingly .'.split()
    for prev, curr in zip([INIT] + sentence, sentence):
        label = f'P({curr} | {prev})'
        print(f'{label:>22}: {bigrams[prev].get(curr, 0):.4f}')
    test = read_paragraphs(BOOKS[6:])
    known = {word for words in training for word in words}
    zeros = [words for words in test if sequence_probability(bigrams, words) == -math.inf]
    unknown = sum(any(word not in known for word in words) for words in zeros)
    print(f'{len(zeros)} of {len(test)} paragraphs have probability 0')
    print(f'{unknown} with an unknown word, {len(zeros) - unknown} only with unseen pairs')
