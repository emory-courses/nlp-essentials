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

from src.ngram_models import BOOKS, get_ngrams, read_paragraphs, top
from src.trigram_model import Pair, Trigram, add_boundaries, join_pairs, trigram_estimation


def apply_temperature(probs: dict[Pair, float], temperature: float) -> dict[Pair, float]:
    weights = {pair: prob ** (1 / temperature) for pair, prob in probs.items()}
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


def sample(trigrams: Trigram, start: Pair, length: int, rng: random.Random, temperature: float = 1.0, k: int | None = None, p: float = 1.0) -> list[Pair]:
    sequence = [start]
    while len(sequence) < length and sequence[-1] in trigrams:
        probs = apply_temperature(trigrams[sequence[-1]], temperature)
        if k is not None: probs = top_k(probs, k)
        probs = top_p(probs, p)
        sequence.append(rng.choices(list(probs), weights=probs.values())[0])
    return sequence


def different_trigrams(texts: list[list[Pair]]) -> float:
    ngrams = get_ngrams(texts, 2)[:5000]
    return len(set(ngrams)) / len(ngrams)


if __name__ == '__main__':
    # Random Choice
    training = add_boundaries(read_paragraphs(BOOKS[:6]))
    trigrams = trigram_estimation(training)
    probs = trigrams['"', 'said']
    print(f'{len(probs)} pairs, such as:')
    for pair, prob in top(probs, 3): print(f'  {pair}: {prob:.3f}')

    rng = random.Random(0)
    print('5 choices:')
    for pair in rng.choices(list(probs), weights=probs.values(), k=5): print(f'  {pair}')

    counts = Counter(rng.choices(list(probs), weights=probs.values(), k=1000))
    print(f"{'':>7}  {'expected':>8}  {'actual':>6}")
    for pair, prob in top(probs, 5): print(f'{pair[1]:>7}  {prob:>8.3f}  {counts[pair] / 1000:>6.3f}')

    # Temperature
    temperatures = [0.2, 0.5, 1.0, 2.0]
    print(f"{'':>7}", *[f'T = {t}' for t in temperatures])
    for word in ['the', 'Dorothy', 'Ozma']:
        print(f'{word:>7}', *[f"{apply_temperature(probs, t)['said', word]:>7.3f}" for t in temperatures])

    # Top-k and Top-p
    print(f"{'':>11}  {'all words':>9}  {'top-k (k = 5)':>17}  {'top-p (p = 0.9)':>15}")
    for start in [('the', 'Emerald'), ('looked', 'at'), ('"', 'said'), ('of', 'the')]:
        after = trigrams[start]
        covered = sum(after[pair] for pair in top_k(after, 5))
        print(f"{' '.join(start):>11}  {len(after):>9}  {len(top_k(after, 5)):>10} ({covered:>4.0%})  {len(top_p(after, 0.9)):>15}")

    # Text Quality
    for temperature in [0.2, 2.0]:
        print(f'T = {temperature}:')
        for seed in range(3): print(' ', join_pairs(sample(trigrams, ('When', 'they'), 15, random.Random(seed), temperature)))
        print()

    settings = {
        'T = 0.2': (0.2, None, 1.0), 'T = 0.5': (0.5, None, 1.0), 'T = 1': (1.0, None, 1.0), 'T = 2': (2.0, None, 1.0),
        'k = 5': (1.0, 5, 1.0), 'k = 50': (1.0, 50, 1.0),
        'p = 0.5': (1.0, None, 0.5), 'p = 0.9': (1.0, None, 0.9)
    }
    books = [list(zip(words, words[1:])) for words in random.Random(0).sample(training, 1000)]
    results = {'books': books}
    for name, (temperature, k, p) in settings.items():
        rng = random.Random(0)
        results[name] = [sample(trigrams, book[0], 300, rng, temperature, k, p) for book in books]

    print(f"{'':>7}  {'different trigrams':>18}  {'words per text':>14}")
    for name, texts in results.items():
        print(f'{name:>7}  {different_trigrams(texts):>18.0%}  {sum(len(text) - 1 for text in texts) / len(texts):>14.1f}')
