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
from collections import Counter

from src.greedy_search import greedy_search
from src.ngram_models import BOOKS, read_paragraphs
from src.trigram_model import END, Pair, Trigram, add_boundaries, join_pairs, trigram_estimation


def beam_search(trigrams: Trigram, start: Pair, length: int, k: int) -> list[tuple[list[Pair], float]]:
    beams = [([start], 0.0)]
    for _ in range(length - 1):
        candidates = [(sequence, score) for sequence, score in beams if sequence[-1][1] == END]
        candidates += [(sequence + [curr], score + math.log(prob))
                       for sequence, score in beams if sequence[-1][1] != END
                       for curr, prob in trigrams[sequence[-1]].items()]
        beams = sorted(candidates, key=lambda beam: beam[1], reverse=True)[:k]
    return beams


def common_starts(paragraphs: list[list[str]], n: int) -> list[Pair]:
    starts = [(words[1], words[2]) for words in paragraphs if len(words) > 8]
    counts = Counter(start for start in starts if start[0].isalpha() and start[1].isalpha())
    return [start for start, _ in counts.most_common(n)]


if __name__ == '__main__':
    # Beam
    training = add_boundaries(read_paragraphs(BOOKS[:6]))
    trigrams = trigram_estimation(training)
    start = ('When', 'they')
    print('greedy:', join_pairs(greedy_search(trigrams, start, 15)))
    for pairs, score in beam_search(trigrams, start, 15, 3):
        print(f'{score:>6.2f}: {join_pairs(pairs)}')

    # Greedy vs. Beam
    starts = common_starts(training, 40)
    greedy = {start: join_pairs(greedy_search(trigrams, start, 15)) for start in starts}
    beam = {start: join_pairs(beam_search(trigrams, start, 15, 5)[0][0]) for start in starts}
    for start in [('So', 'Dorothy'), ('They', 'were'), ('They', 'now'), ('With', 'this'), ('But', 'the')]:
        print('greedy:', greedy[start])
        print('  beam:', beam[start])
        print()
    for name, texts in [('greedy', greedy), ('beam', beam)]:
        print(f'{name:>6}: {sum(text.endswith(END) for text in texts.values())} of {len(texts)} texts are complete')

    # Limits
    for k in [3, 10, 25]:
        pairs, score = beam_search(trigrams, ('When', 'they'), 15, k)[0]
        print(f'k = {k:>2}: {score:.2f} {join_pairs(pairs)}')

    for k in [1, 5, 25, 100]:
        texts = {start: join_pairs(beam_search(trigrams, start, 15, k)[0][0]).removesuffix(' ' + END) for start in starts}
        average = sum(len(text.split()) for text in texts.values()) / len(texts)
        print(f"k = {k:>3}: {average:>4.1f} words  {texts['With', 'this']}")
