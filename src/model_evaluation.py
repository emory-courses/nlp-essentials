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
from collections.abc import Callable

from src.entropy_and_perplexity import perplexity
from src.ngram_models import BOOKS, bigram_estimation, read_paragraphs
from src.sequence_probability import add_init
from src.smoothing import bigram_smoothing, interpolated_bigram, smoothed_bigram, smoothed_unigram, unigram_smoothing


def build_models(paragraphs: list[list[str]]) -> dict[str, Callable[[str, str], float]]:
    unigrams, bigrams = unigram_smoothing(paragraphs), bigram_estimation(add_init(paragraphs))
    laplace = bigram_smoothing(add_init(paragraphs))
    models = {
        'unigram, Laplace': lambda prev, curr: smoothed_unigram(unigrams, curr),
        'bigram, Laplace': lambda prev, curr: smoothed_bigram(laplace, prev, curr)
    }
    for weight in [0.1, 0.3, 0.5, 0.7, 0.9]:
        models[f'bigram, weight {weight}'] = lambda prev, curr, weight=weight: interpolated_bigram(bigrams, unigrams, prev, curr, weight)
    return models


if __name__ == '__main__':
    # Data Split
    training = read_paragraphs(BOOKS[:5])
    development = read_paragraphs(BOOKS[5:6])
    evaluation = read_paragraphs(BOOKS[6:])
    for name, paragraphs in [('training', training), ('development', development), ('evaluation', evaluation)]:
        print(f'{name:>11}: {sum(len(words) for words in paragraphs):>7,} words')

    # Model Comparison
    print(f"{'':<18}  {'training':>8}  {'development':>11}")
    for name, model in build_models(training).items():
        print(f'{name:<18}  {perplexity(model, training):>8.0f}  {perplexity(model, development):>11.0f}')

    models = build_models(training)
    names = ['unigram, Laplace', 'bigram, Laplace', 'bigram, weight 0.7']
    print(f"{'':>19}", *[f'{name:>19}' for name in names])
    for prev, curr in [('Emerald', 'City'), ('said', 'the'), ('Polychrome', 'at')]:
        label = f'P({curr} | {prev})'
        print(f'{label:>18}:', *[f'{models[name](prev, curr):>19.4f}' for name in names])

    # Final Evaluation
    five, six = build_models(training), build_models(training + development)
    print(f"{'':<18}  {'5 books':>7}  {'6 books':>7}")
    for name in names:
        print(f'{name:<18}  {perplexity(five[name], evaluation):>7.0f}  {perplexity(six[name], evaluation):>7.0f}')
