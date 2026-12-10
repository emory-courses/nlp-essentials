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
import random

from src.ngram_models import Bigram, Unigram, bigram_estimation


def greedy_search(bigrams: Bigram, word: str, length: int) -> list[str]:
    sequence = [word]

    while len(sequence) < length and sequence[-1] in bigrams:
        probs = bigrams[sequence[-1]]
        sequence.append(max(probs, key=probs.get))

    return sequence


def beam_search(bigrams: Bigram, word: str, length: int, k: int = 5) -> list[tuple[list[str], float]]:
    beams = [([word], 0.0)]

    for _ in range(length - 1):
        candidates = [(sequence + [curr], score + math.log(prob))
                      for sequence, score in beams
                      for curr, prob in bigrams.get(sequence[-1], dict()).items()]
        if not candidates:
            break
        beams = sorted(candidates, key=lambda x: x[1], reverse=True)[:k]

    return beams


def apply_temperature(probs: Unigram, temperature: float) -> Unigram:
    top = max(probs.values())
    weights = {word: (prob / top) ** (1 / temperature) for word, prob in probs.items()}
    total = sum(weights.values())
    return {word: weight / total for word, weight in weights.items()}


def top_k(probs: Unigram, k: int) -> Unigram:
    kept = sorted(probs.items(), key=lambda x: x[1], reverse=True)[:k]
    total = sum(prob for _, prob in kept)
    return {word: prob / total for word, prob in kept}


def top_p(probs: Unigram, p: float) -> Unigram:
    kept, total = list(), 0.0

    for word, prob in sorted(probs.items(), key=lambda x: x[1], reverse=True):
        kept.append((word, prob))
        total += prob
        if total >= p:
            break

    return {word: prob / total for word, prob in kept}


def sample(bigrams: Bigram, word: str, length: int, temperature: float = 1.0, p: float = 1.0,
           seed: int | None = None) -> list[str]:
    rng = random.Random(seed)
    sequence = [word]

    while len(sequence) < length and sequence[-1] in bigrams:
        probs = top_p(apply_temperature(bigrams[sequence[-1]], temperature), p)
        sequence.append(rng.choices(list(probs), weights=list(probs.values()))[0])

    return sequence


if __name__ == '__main__':
    bigrams = bigram_estimation('dat/chronicles_of_narnia.txt')

    print(' '.join(greedy_search(bigrams, 'I', 20)))

    for sequence, score in beam_search(bigrams, 'I', 10, k=3):
        print(f'{score:.4f}', ' '.join(sequence))

    for temperature in [0.5, 1.0, 1.5]:
        print(temperature, ' '.join(sample(bigrams, 'I', 20, temperature=temperature, seed=0)))

    print('top-p', ' '.join(sample(bigrams, 'I', 20, p=0.9, seed=0)))
