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

from src.ngram_models import BOOKS, Unigram, bigram_estimation, read_paragraphs
from src.sequence_probability import INIT, add_init
from src.smoothing import interpolated_bigram, unigram_smoothing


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
    print(f"perplexity of a die: {perplexity(dice, [['3', '1', '6', '6']]):.1f}")

    unigrams = unigram_smoothing(training)
    model = lambda prev, curr: interpolated_bigram(bigrams, unigrams, prev, curr)
    for sentence in ['Suddenly they heard a scream .', 'Suddenly a scream they heard .']:
        print(f'perplexity {perplexity(model, [sentence.split()]):.0f}: {sentence}')
