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

from typing import TypeAlias

from src.ngram_models import BOOKS, bigram_estimation, read_paragraphs, top
from src.sequence_probability import INIT


Pair: TypeAlias = tuple[str, str]
Trigram: TypeAlias = dict[Pair, dict[Pair, float]]


def trigram_estimation(paragraphs: list[list[str]]) -> Trigram:
    pairs = [list(zip(words, words[1:])) for words in paragraphs]
    return bigram_estimation(pairs)


def join_pairs(pairs: list[Pair]) -> str:
    return ' '.join([pairs[0][0]] + [curr for _, curr in pairs])


END = '[END]'


def add_boundaries(paragraphs: list[list[str]]) -> list[list[str]]:
    return [[INIT] + words + [END] for words in paragraphs]


if __name__ == '__main__':
    # Context
    training = read_paragraphs(BOOKS[:6])
    bigrams = bigram_estimation(training)
    starts = [('There', 'was'), ('Dorothy', 'was')]
    for prev, curr in starts:
        print(f'after "{prev} {curr}":')
        for word, prob in top(bigrams[curr], 4): print(f'{word:>9} {prob:.2f}')
        print()

    # Estimation
    trigrams = trigram_estimation(training)
    for start in starts:
        print(f'after "{start[0]} {start[1]}":')
        for (_, word), prob in top(trigrams[start], 4): print(f'{word:>9} {prob:.2f}')
        print()

    # End of Text
    bounded = trigram_estimation(add_boundaries(training))
    for start in [('.', '"'), (',', '"')]:
        print(f"after '{start[0]} {start[1]}':")
        for (_, word), prob in top(bounded[start], 4): print(f'{word:>9} {prob:.2f}')
        print()
