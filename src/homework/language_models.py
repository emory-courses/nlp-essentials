# ========================================================================
# Copyright 2024 Emory University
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

from src.ngram_models import Bigram

UNKNOWN = ''
INIT = '[INIT]'


def bigram_model(filepath: str) -> Bigram:
    """
    Build a bigram language model from text file using Laplace smoothing, normalization, and initial word probabilities.

    :param filepath: Path to a text file.
    :return: Nested dictionary where:
             - Outer key is previous word (including INIT and UNKNOWN)
             - Inner key is current word (including UNKNOWN)
             - Value is P(current|previous) probability
    """
    # TODO: Task 1
    return dict()


def sequence_probability(bigram_probs: Bigram, words: list[str]) -> float:
    """
    Estimate the probability of a sequence, including the probability of its first word following INIT.

    :param bigram_probs: Bigram probabilities from bigram_model().
    :param words: The sequence of words.
    :return: Log probability of the sequence using natural log.
    """
    # TODO: Task 2
    return 0.0


def perplexity(bigram_probs: Bigram, filepath: str) -> float:
    """
    :param bigram_probs: Bigram probabilities from bigram_model().
    :param filepath: Path to a text file, where each line is a sequence.
    :return: Perplexity of the model on the file.
    """
    # TODO: Task 2
    return 0.0


if __name__ == '__main__':
    filepath = 'dat/chronicles_of_narnia.txt'
    bigram_probs = bigram_model(filepath)
    sequence_probability(bigram_probs, ['You', 'are', 'here', '.'])
    perplexity(bigram_probs, filepath)
