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
from collections.abc import Callable

from src.ngram_models import BOOKS, Unigram, bigram_estimation, read_paragraphs, unigram_estimation
from src.sequence_probability import INIT, add_init
from src.smoothing import bigram_smoothing, interpolated_bigram, smoothed_bigram, smoothed_unigram, unigram_smoothing


def self_information(prob: float) -> float:
    return math.log2(1 / prob)


def entropy(probs: Unigram) -> float:
    return sum(prob * self_information(prob) for prob in probs.values())


def perplexity(model: Callable[[str, str], float], paragraphs: list[list[str]]) -> float:
    logs = [math.log2(model(prev, curr)) for words in paragraphs for prev, curr in zip([INIT] + words, words)]
    return 2 ** (-sum(logs) / len(logs))


if __name__ == '__main__':
    # Entropy
    for prob in [1.0, 0.5, 0.25, 0.01]: print(f'{prob:>4}: {self_information(prob):.2f} bits')
    training = read_paragraphs(BOOKS[:6])
    bigrams = bigram_estimation(add_init(training))
    for prev in ['Emerald', 'Tin', 'said', 'the']: print(f'{prev:>7}: {entropy(bigrams[prev]):.2f} bits, {len(bigrams[prev]):>4} next words')

    # Perplexity
    dice = lambda prev, curr: 1 / 6
    print(f"{perplexity(dice, [['3', '1', '6', '6']]):.1f}")

    # Model Comparison
    test = read_paragraphs(BOOKS[6:])
    unigrams, laplace = unigram_smoothing(training), bigram_smoothing(add_init(training))
    models = {
        'unigram, Laplace': lambda prev, curr: smoothed_unigram(unigrams, curr),
        'bigram, Laplace': lambda prev, curr: smoothed_bigram(laplace, prev, curr),
        'bigram, interpolated': lambda prev, curr: interpolated_bigram(bigrams, unigrams, prev, curr)
    }
    print(f"{'':<20} {'training':>8} {'test':>5}")
    for name, model in models.items(): print(f'{name:<20} {perplexity(model, training):>8.0f} {perplexity(model, test):>5.0f}')

    # Development Data
    development = read_paragraphs(BOOKS[5:6])
    first = read_paragraphs(BOOKS[:5])
    first_unigrams, first_bigrams = unigram_smoothing(first), bigram_estimation(add_init(first))
    for weight in [0.1, 0.3, 0.5, 0.7, 0.9]:
        model = lambda prev, curr: interpolated_bigram(first_bigrams, first_unigrams, prev, curr, weight)
        print(f'weight {weight}: {perplexity(model, development):.0f}')
    final = lambda prev, curr: interpolated_bigram(bigrams, unigrams, prev, curr, 0.7)
    print(f'test, weight 0.7: {perplexity(final, test):.0f}')
