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

from collections import Counter

import numpy as np

from src.distributional_hypothesis import bag_of_words, vocabulary
from src.ngram_models import BOOKS, read_paragraphs


def to_matrix(vectors: list[Counter[int]], size: int) -> np.ndarray:
    matrix = np.zeros((len(vectors), size), dtype=np.float32)
    for i, vector in enumerate(vectors):
        for j, count in vector.items(): matrix[i, j] = count
    return matrix


def document_term_matrix(documents: list[list[str]], vocab: dict[str, int]) -> np.ndarray:
    return to_matrix([bag_of_words(words, vocab) for words in documents], len(vocab))


def lsa(matrix: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    U, S, Vt = np.linalg.svd(matrix, full_matrices=False)
    return U[:, :k] * S[:k], Vt[:k].T * S[:k]


def most_similar(vectors: np.ndarray, vocab: dict[str, int], target: np.ndarray, n: int) -> list[tuple[str, float]]:
    similarities = vectors @ target / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(target))
    words = list(vocab)
    return [(words[i], similarities[i]) for i in np.argsort(-similarities)[:n]]


if __name__ == '__main__':
    # Document-Term Matrix
    with open('dat/latent_semantic_analysis.txt') as fin:
        documents = [line.split() for line in fin]
    vocab = vocabulary(documents, 1)
    matrix = document_term_matrix(documents, vocab)
    print(' ' * 20, *[f' {word}' for word in vocab])
    for words, row in zip(documents, matrix): print(f"{' '.join(words):>20}", *[f'{count:>{len(word) + 1}.0f}' for word, count in zip(vocab, row)])

    # Singular Value Decomposition
    U, S, Vt = np.linalg.svd(matrix, full_matrices=False)
    print('U: ', U.shape)
    print('S: ', S.shape)
    print('Vt:', Vt.shape)
    print('same matrix:', np.allclose(U * S @ Vt, matrix, atol=1e-5))
    print('S:', ' '.join(f'{value:.2f}' for value in S))

    # Interpretable Vectors
    document_vectors, word_vectors = lsa(matrix, 4)
    for words, vector in zip(documents, document_vectors): print(f"{' '.join(words):>20}", *[f'{value + 0:>5.1f}' for value in vector.round(1)])

    for word, vector in zip(vocab, word_vectors): print(f'{word:>5}', *[f'{value + 0:>5.1f}' for value in vector.round(1)])

    # Word Embeddings from Books
    paragraphs = [[word.lower() for word in words] for words in read_paragraphs(BOOKS[:6])]
    vocab = vocabulary(paragraphs, 5)
    matrix = document_term_matrix(paragraphs, vocab)
    nonzero = np.count_nonzero(matrix)
    print('shape: ', matrix.shape)
    print(f'dense:  {matrix.size:>10,} numbers')
    print(f'sparse: {nonzero:>10,} numbers ({nonzero / matrix.size:.2%})')

    _, word_vectors = lsa(matrix, 50)
    for word in ['road', 'river', 'happy', 'witch', 'king']:
        found = most_similar(word_vectors, vocab, word_vectors[vocab[word]], 5)[1:]
        print(f'{word:>5}:', '  '.join(f'{other:<11}  {similarity:.2f}' for other, similarity in found))
