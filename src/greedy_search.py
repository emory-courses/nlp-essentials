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

from src.ngram_models import BOOKS, read_paragraphs, top
from src.trigram_model import Pair, Trigram, add_boundaries, join_pairs, trigram_estimation


def greedy_search(trigrams: Trigram, start: Pair, length: int) -> list[Pair]:
    sequence = [start]
    while len(sequence) < length and sequence[-1] in trigrams:
        probs = trigrams[sequence[-1]]
        sequence.append(max(probs, key=probs.get))
    return sequence


if __name__ == '__main__':
    # Generation Loop
    training = add_boundaries(read_paragraphs(BOOKS[:6]))
    trigrams = trigram_estimation(training)
    for start in [('So', 'Dorothy'), ('Emerald', 'City'), ('They', 'were'), ('The', 'Scarecrow')]:
        print(join_pairs(greedy_search(trigrams, start, 20)))

    # Repetition
    for start in [('"', 'said'), ('said', 'the'), ('the', 'Scarecrow'), ('Scarecrow', ','), (',', '"')]:
        (_, word), prob = top(trigrams[start], 1)[0]
        print(f"{' '.join(start):>13} -> {word:<9} {prob:.2f}")
