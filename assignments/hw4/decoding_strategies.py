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

from assignments.hw3.language_models import bigram_model
from src.ngram_models import Bigram


def sequence_generator(bigram_probs: Bigram, init_word: str, length: int = 20) -> tuple[list[str], float]:
    """
    Generate a sequence of specified length starting with given word.

    :param bigram_probs: Bigram probabilities from bigram_model().
    :param init_word: First word in sequence.
    :param length: Number of words to generate.
    :return: Tuple containing:
             - list[str]: Generated sequence
             - float: Log probability of sequence using natural log
    """
    # TODO: Task 1
    return ([], 0.0)


def sequence_generator_plus(bigram_probs: Bigram, init_word: str, length: int = 20) -> tuple[list[str], float]:
    """
        Generate a sequence of specified length starting with given word, which generates sequences with
        higher probability scores and better semantic coherence compared to sequence_generator().

        :param bigram_probs: Bigram probabilities from bigram_model().
        :param init_word: First word in sequence.
        :param length: Number of words to generate.
        :return: Tuple containing:
                 - list[str]: Generated sequence
                 - float: Log probability of sequence using natural log
        """
    # TODO: Extra Credit
    return ([], 0.0)


def beam_search_generator(bigram_probs: Bigram, init_word: str, length: int = 20,
                          beam_size: int = 5) -> tuple[list[str], float]:
    """
    Generate the most probable sequence found by beam search.

    :return: Tuple of the generated sequence and its log probability using natural log.
    """
    # TODO: Task 2
    return ([], 0.0)


def sampling_generator(bigram_probs: Bigram, init_word: str, length: int = 20, temperature: float = 1.0,
                       top_p: float = 1.0, seed: int = 0) -> tuple[list[str], float]:
    """
    Generate a sequence by sampling with temperature and top-p.

    :return: Tuple of the generated sequence and its log probability using natural log,
             computed from the original probabilities.
    """
    # TODO: Task 3
    return ([], 0.0)


if __name__ == '__main__':
    bigram_probs = bigram_model('dat/chronicles_of_narnia.txt')
    sequence_generator(bigram_probs, 'You')
    beam_search_generator(bigram_probs, 'You')
    sampling_generator(bigram_probs, 'You')
