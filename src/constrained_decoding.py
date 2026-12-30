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

from src.ngram_models import BOOKS, read_paragraphs, top
from src.sampling import sample
from src.sequence_probability import INIT
from src.trigram_model import END, Pair, Trigram, add_boundaries, join_pairs, trigram_estimation

NAMES = {'Dorothy', 'Ozma', 'Tiktok', 'Tip', 'Zeb', 'Billina', 'Polychrome', 'Jinjur'}
VERBS = {'said', 'asked', 'replied', 'answered', 'cried', 'exclaimed'}


def to_records(paragraphs: list[list[str]]) -> list[list[str]]:
    records = []
    for words in paragraphs:
        marks = [i for i, word in enumerate(words) if word == '"']
        for begin, end in zip(marks[::2], marks[1::2]):
            quote, after = words[begin + 1:end], words[end + 1:end + 3]
            if quote and len(after) == 2 and after[0] in VERBS and after[1] in NAMES:
                records.append(['{', '"speaker"', ':', '"', after[1], '"', ',', '"quote"', ':', '"'] + quote + ['"', '}'])
    return records


def constrain(probs: dict[Pair, float], allowed: set[Pair]) -> dict[Pair, float]:
    kept = {pair: prob for pair, prob in probs.items() if pair in allowed}
    total = sum(kept.values())
    return {pair: prob / total for pair, prob in kept.items()}


FORM = ['{', '"speaker"', ':', '"', 'NAME', '"', ',', '"quote"', ':', '"', 'FIRST', 'REST', '}', END]


def next_state(state: int, word: str) -> int | None:
    match FORM[state]:
        case 'NAME' if word in NAMES: return state + 1
        case 'FIRST' if word not in NAMES | {'"', END}: return state + 1
        case 'REST' if word not in {'"', END}: return state
        case 'REST' if word == '"': return state + 1
        case token if word == token: return state + 1
    return None


def constrained_sample(trigrams: Trigram, start: Pair, rng: random.Random) -> list[Pair]:
    sequence, state = [start], next_state(0, start[1])
    while state < len(FORM):
        probs = trigrams[sequence[-1]]
        probs = constrain(probs, {pair for pair in probs if next_state(state, pair[1]) is not None})
        sequence.append(rng.choices(list(probs), weights=probs.values())[0])
        state = next_state(state, sequence[-1][1])
    return sequence


def fits(sequence: list[Pair]) -> bool:
    state = 0
    for _, word in sequence:
        state = next_state(state, word)
        if state is None: return False
    return state == len(FORM)


if __name__ == '__main__':
    # JSON Records
    training = add_boundaries(to_records(read_paragraphs(BOOKS[:6])))
    trigrams = trigram_estimation(training)
    start = (INIT, '{')
    print(f'{len(training)} records, such as:')
    print(' '.join(training[0][1:-1]))
    print()

    rng = random.Random(0)
    print('Written by the model:')
    for _ in range(5): print(join_pairs(sample(trigrams, start, 300, rng)[1:]))

    # Allowed Words
    probs = trigrams[':', '"']
    names = constrain(probs, {pair for pair in probs if pair[1] in NAMES})
    print(f"{'':>7}  {'free':>5}  {'only names':>10}")
    for pair, prob in top(probs, 5): print(f'{pair[1]:>7}  {prob:>5.3f}  {names.get(pair, 0):>10.3f}')

    rng = random.Random(0)
    for _ in range(5): print(join_pairs(constrained_sample(trigrams, start, rng)[1:]))

    rng = random.Random(0)
    texts = {
        'without constraint': [sample(trigrams, start, 300, rng) for _ in range(1000)],
        'with constraint': [constrained_sample(trigrams, start, rng) for _ in range(1000)]
    }
    for name, sequences in texts.items():
        print(f'{name:>18}: {sum(map(fits, sequences)):>5,} of {len(sequences):,} fit')
