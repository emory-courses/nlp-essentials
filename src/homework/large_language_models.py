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


def read_documents(filepath: str) -> list[tuple[int, str]]:
    """
    :param filepath: path to a TSV file, where each line is a label and a document.
    :return: the list of (label, document) pairs.
    """
    with open(filepath) as fin:
        pairs = [line.rstrip('\n').split('\t', 1) for line in fin if line.strip()]
    return [(int(label), document) for label, document in pairs]


def sample_documents(filepath: str, n: int = 100, seed: int = 42) -> list[tuple[int, str]]:
    """
    :return: the same n documents from the file every time it is called with the same arguments.
    """
    return random.Random(seed).sample(read_documents(filepath), n)


def classify_zero_shot(document: str) -> int:
    """
    :param document: the document to classify.
    :return: the sentiment label from 0 (very negative) to 4 (very positive).
    """
    # TODO: Task 1
    return 0


def select_examples(train: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """
    :param train: the training documents.
    :return: no more than 10 of them to use as examples.
    """
    # TODO: Task 2
    return list()


def classify_few_shot(document: str, examples: list[tuple[int, str]]) -> int:
    """
    :param document: the document to classify.
    :param examples: the labeled examples to include in the prompt.
    :return: the sentiment label from 0 (very negative) to 4 (very positive).
    """
    # TODO: Task 2
    return 0


def evaluate(gold: list[int], pred: list[int]) -> tuple[float, Counter]:
    """
    :param gold: the correct labels.
    :param pred: the predicted labels.
    :return: the accuracy, and the count of every (gold, predicted) pair.
    """
    # TODO: Task 3
    return 0.0, Counter()


if __name__ == '__main__':
    train = read_documents('dat/sentiment_treebank/sst_trn.tsv')
    dev = sample_documents('dat/sentiment_treebank/sst_dev.tsv')
    examples = select_examples(train)
    gold = [label for label, _ in dev]

    for name, pred in [
        ('zero-shot', [classify_zero_shot(document) for _, document in dev]),
        ('few-shot', [classify_few_shot(document, examples) for _, document in dev])
    ]:
        accuracy, matrix = evaluate(gold, pred)
        print(f'{name}: {accuracy:.2%}')
        print(matrix)
