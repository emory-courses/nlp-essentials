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

from src.beam_search import beam_search
from src.ngram_models import BOOKS, get_ngrams, read_paragraphs, top
from src.trigram_model import Pair, Trigram, add_boundaries, join_pairs, trigram_estimation


def apply_temperature(probs: dict[Pair, float], temperature: float) -> dict[Pair, float]:
    highest = max(probs.values())
    weights = {pair: (prob / highest) ** (1 / temperature) for pair, prob in probs.items()}
    total = sum(weights.values())
    return {pair: weight / total for pair, weight in weights.items()}


def top_k(probs: dict[Pair, float], k: int) -> dict[Pair, float]:
    kept = top(probs, k)
    total = sum(prob for _, prob in kept)
    return {pair: prob / total for pair, prob in kept}


def top_p(probs: dict[Pair, float], p: float) -> dict[Pair, float]:
    kept, total = {}, 0.0
    for pair, prob in top(probs, len(probs)):
        kept[pair] = prob
        total += prob
        if total >= p: break
    return {pair: prob / total for pair, prob in kept.items()}


def sample(trigrams: Trigram, start: Pair, length: int, rng: random.Random, temperature: float = 1.0, p: float = 1.0) -> list[Pair]:
    sequence = [start]
    while len(sequence) < length and sequence[-1] in trigrams:
        probs = top_p(apply_temperature(trigrams[sequence[-1]], temperature), p)
        sequence.append(rng.choices(list(probs), weights=probs.values())[0])
    return sequence


def different_trigrams(texts: list[list[Pair]], n: int = 5000) -> float:
    ngrams = get_ngrams(texts, 2)[:n]
    return len(set(ngrams)) / len(ngrams)


if __name__ == '__main__':
    # Random Choice
    training = add_boundaries(read_paragraphs(BOOKS[:6]))
    trigrams = trigram_estimation(training)
    probs = trigrams['"', 'said']
    counts = Counter(random.Random(0).choices(list(probs), weights=probs.values(), k=1000))
    print(f"{'':>7} {'probability':>11} {'chosen':>7}")
    for pair, prob in top(probs, 5): print(f'{pair[1]:>7} {prob:>11.3f} {counts[pair] / 1000:>7.3f}')

    # Temperature
    temperatures = [0.2, 0.5, 1.0, 2.0]
    print(f"{'':>7}", *[f'T = {t}' for t in temperatures])
    for word in ['the', 'Dorothy', 'Ozma']:
        print(f'{word:>7}', *[f"{apply_temperature(probs, t)['said', word]:>7.3f}" for t in temperatures])

    # Top-k and Top-p
    print(f"{'':>11} {'all words':>9} {'top-k (k = 5)':>17} {'top-p (p = 0.9)':>15}")
    for start in [('the', 'Emerald'), ('looked', 'at'), ('"', 'said'), ('of', 'the')]:
        after = trigrams[start]
        covered = sum(after[pair] for pair in top_k(after, 5))
        print(f"{' '.join(start):>11} {len(after):>9} {len(top_k(after, 5)):>10} ({covered:>4.0%}) {len(top_p(after, 0.9)):>15}")

    # Text Quality
    settings = {'T = 0.2': (0.2, 1.0), 'T = 0.5': (0.5, 1.0), 'T = 1': (1.0, 1.0), 'T = 2': (2.0, 1.0), 'p = 0.5': (1.0, 0.5), 'p = 0.9': (1.0, 0.9)}
    for name, (temperature, p) in settings.items():
        print(f"{name:>7}: {join_pairs(sample(trigrams, ('When', 'they'), 20, random.Random(3), temperature, p))}")

    books = [list(zip(words, words[1:])) for words in random.Random(0).sample(training, 1000)]
    beams = {start: beam_search(trigrams, start, 300, 5)[0][0] for start in {book[0] for book in books}}
    results = {'books': books, 'beam': [beams[book[0]] for book in books]}
    for name, (temperature, p) in settings.items():
        rng = random.Random(0)
        results[name] = [sample(trigrams, book[0], 300, rng, temperature, p) for book in books]

    print(f"{'':>7} {'different trigrams':>18} {'words per text':>14}")
    for name, texts in results.items():
        different = '' if name == 'beam' else f'{different_trigrams(texts):.0%}'
        print(f'{name:>7} {different:>18} {sum(len(text) - 1 for text in texts) / len(texts):>14.1f}')
