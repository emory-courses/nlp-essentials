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
from src.ngram_models import BOOKS, Bigram, Unigram, bigram_count, bigram_estimation, read_paragraphs, unigram_count, unigram_estimation
from src.sequence_probability import add_init

UNKNOWN = '[UNKNOWN]'


def unigram_smoothing(paragraphs: list[list[str]]) -> Unigram:
    counts = unigram_count(paragraphs)
    counts[UNKNOWN] = 0
    total = counts.total() + len(counts)
    return {word: (count + 1) / total for word, count in counts.items()}


def smoothed_unigram(unigrams: Unigram, word: str) -> float:
    return unigrams.get(word, unigrams[UNKNOWN])


def bigram_smoothing(paragraphs: list[list[str]]) -> Bigram:
    counts = bigram_count(paragraphs)
    vocab = {curr for counter in counts.values() for curr in counter} | {UNKNOWN}
    bigrams = {UNKNOWN: {UNKNOWN: 1 / len(vocab)}}
    for prev, counter in counts.items():
        total = counter.total() + len(vocab)
        bigrams[prev] = {curr: (count + 1) / total for curr, count in counter.items()}
        bigrams[prev][UNKNOWN] = 1 / total
    return bigrams


def smoothed_bigram(bigrams: Bigram, prev: str, curr: str) -> float:
    probs = bigrams.get(prev, bigrams[UNKNOWN])
    return probs.get(curr, probs[UNKNOWN])


def interpolated_bigram(bigrams: Bigram, unigrams: Unigram, prev: str, curr: str, weight: float = 0.5) -> float:
    unigram = smoothed_unigram(unigrams, curr)
    if prev not in bigrams: return unigram
    return weight * bigrams[prev].get(curr, 0) + (1 - weight) * unigram


if __name__ == '__main__':
    training = read_paragraphs(BOOKS[:6])

    # Laplace Smoothing
    before, after = unigram_estimation(training), unigram_smoothing(training)
    for word in ['Dorothy', 'Polychrome', 'wonderingly', 'Quox']:
        print(f'{word:>11}: {before.get(word, 0):.7f} -> {smoothed_unigram(after, word):.7f}')

    # Smoothed Bigrams
    unsmoothed, smoothed = bigram_estimation(add_init(training)), bigram_smoothing(add_init(training))
    pairs = [('said', 'the'), ('said', 'Dorothy'), ('Polychrome', 'looked'), ('Quox', 'looked')]
    for prev, curr in pairs:
        label = f'P({curr} | {prev})'
        print(f'{label:>22}: {unsmoothed.get(prev, {}).get(curr, 0):.5f} -> {smoothed_bigram(smoothed, prev, curr):.5f}')
    total = sum(smoothed_bigram(smoothed, 'said', word) for word in after)
    seen = sum(smoothed_bigram(smoothed, 'said', curr) for curr in unsmoothed['said'])
    print(f' all words after "said": {total:.4f}')
    print(f'      seen after "said": {seen:.4f}')
    print(f'never seen after "said": {total - seen:.4f}')

    # Interpolation
    for prev, curr in pairs:
        label = f'P({curr} | {prev})'
        print(f'{label:>22}: {interpolated_bigram(unsmoothed, after, prev, curr):.5f}')
    total = sum(interpolated_bigram(unsmoothed, after, 'said', word) for word in after)
    seen = sum(interpolated_bigram(unsmoothed, after, 'said', curr) for curr in unsmoothed['said'])
    print(f' all words after "said": {total:.4f}')
    print(f'      seen after "said": {seen:.4f}')
    print(f'never seen after "said": {total - seen:.4f}')
    print(f"{'':>22}  {'Laplace':>7}  {'interpolation':>13}")
    for curr in ['at', 'carpet']:
        label = f'P({curr} | Polychrome)'
        print(f"{label:>22}: {smoothed_bigram(smoothed, 'Polychrome', curr):.5f}  {interpolated_bigram(unsmoothed, after, 'Polychrome', curr):>13.5f}")
