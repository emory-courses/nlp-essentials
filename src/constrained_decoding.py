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

import random
from collections import Counter

from src.greedy_search import greedy_search
from src.ngram_models import BOOKS, Bigram, bigram_estimation, read_paragraphs
from src.sampling import sample
from src.sequence_probability import INIT
from src.trigram_model import END, Pair, Trigram, add_boundaries, join_pairs, trigram_estimation


def constrain(probs: dict[Pair, float], allowed: set[Pair]) -> dict[Pair, float]:
    kept = {pair: prob for pair, prob in probs.items() if pair in allowed}
    total = sum(kept.values())
    return {pair: prob / total for pair, prob in kept.items()}


def greedy_no_repeat(trigrams: Trigram, start: Pair, length: int) -> list[Pair]:
    sequence = [start]
    while len(sequence) < length and sequence[-1] in trigrams:
        probs = trigrams[sequence[-1]]
        used = {curr for prev, curr in zip(sequence, sequence[1:]) if prev == sequence[-1]}
        probs = constrain(probs, probs.keys() - used)
        if not probs: break
        sequence.append(max(probs, key=probs.get))
    return sequence


NAMES = {'Dorothy', 'Ozma', 'Tiktok', 'Tip', 'Zeb', 'Billina', 'Polychrome', 'Jinjur'}


def next_state(state: str, word: str) -> str | None:
    match state, word:
        case 'start', '"': return 'quote'
        case 'quote', '"': return 'verb'
        case 'quote', _ if word != END: return 'quote'
        case 'verb', 'said': return 'name'
        case 'name', _ if word in NAMES: return 'period'
        case 'period', '.': return 'end'
        case 'end', '[END]': return 'done'
    return None


def constrain_form(probs: dict[Pair, float], state: str) -> dict[Pair, float]:
    return constrain(probs, {pair for pair in probs if next_state(state, pair[1])})


def constrained_sample(trigrams: Trigram, bigrams: Bigram, start: Pair, rng: random.Random) -> list[Pair]:
    sequence, state = [start], next_state('start', start[1])
    while state != 'done':
        prev = sequence[-1][1]
        shorter = {(prev, curr): prob for curr, prob in bigrams[prev].items()}
        probs = constrain_form(trigrams.get(sequence[-1], {}), state) or constrain_form(shorter, state)
        if not probs: break
        sequence.append(rng.choices(list(probs), weights=probs.values())[0])
        state = next_state(state, sequence[-1][1])
    return sequence


def fits(sequence: list[Pair]) -> bool:
    state = 'start'
    for _, word in sequence:
        state = next_state(state, word)
        if state is None: return False
    return state == 'done'


if __name__ == '__main__':
    # Allowed Words
    training = add_boundaries(read_paragraphs(BOOKS[:6]))
    trigrams = trigram_estimation(training)
    counts = Counter((words[1], words[2]) for words in training if len(words) > 8 and words[1].isalpha() and words[2].isalpha())
    starts = [start for start, _ in counts.most_common(40)]
    for name, search in [('greedy', greedy_search), ('no repeat', greedy_no_repeat)]:
        texts = [search(trigrams, start, 59) for start in starts]
        print(f"{name:>9}: {join_pairs(search(trigrams, ('When', 'they'), 27))}")
        print(f"{'':>9}  {sum(text[-1][1] == END for text in texts)} of {len(texts)} texts are complete")

    # Form
    bigrams = bigram_estimation(training)
    start = (INIT, '"')
    rng = random.Random(1)
    for _ in range(6): print(join_pairs(constrained_sample(trigrams, bigrams, start, rng)[1:]))

    rng = random.Random(0)
    texts = {
        'sampling without the form': [sample(trigrams, start, 300, rng) for _ in range(1000)],
        'sampling with the form': [constrained_sample(trigrams, bigrams, start, rng) for _ in range(1000)],
        'paragraphs of the books': [list(zip(words, words[1:])) for words in training]
    }
    for name, sequences in texts.items():
        print(f'{name:>25}: {sum(map(fits, sequences)):>3} of {len(sequences):>5,} fit')
