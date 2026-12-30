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

import numpy as np

from src.distributional_hypothesis import context_vectors, vocabulary
from src.latent_semantic_analysis import document_term_matrix, lsa, most_similar, to_matrix
from src.neural_networks import softmax
from src.ngram_models import BOOKS, read_paragraphs


def adagrad(weights: np.ndarray, gradient: np.ndarray, squares: np.ndarray):
    squares += gradient ** 2
    weights -= 0.1 * gradient / np.sqrt(squares + 1e-8)


def skip_gram(X: np.ndarray, counts: np.ndarray, size: int, steps: int, seed: int) -> tuple[np.ndarray, list[float]]:
    rng = np.random.default_rng(seed)
    A = rng.normal(0, 0.1, (X.shape[1], size)).astype(np.float32)
    B = rng.normal(0, 0.1, (size, counts.shape[1])).astype(np.float32)
    squares_A, squares_B = np.zeros_like(A), np.zeros_like(B)
    totals, losses = counts.sum(axis=1, keepdims=True), []
    for _ in range(steps):
        H = X @ A
        probs = softmax(H @ B)
        losses.append(-(counts * np.log(probs)).sum() / counts.sum())
        error = probs * totals - counts
        gradient_A, gradient_B = X.T @ (error @ B.T), H.T @ error
        adagrad(A, gradient_A, squares_A)
        adagrad(B, gradient_B, squares_B)
    return A, losses


def subwords(word: str) -> list[str]:
    word = f'<{word}>'
    return [word[i:i + n] for n in (3, 4) for i in range(len(word) - n + 1)]


def analogy(vectors: np.ndarray, vocab: dict[str, int], a: str, b: str, c: str) -> list[str]:
    x, y, z = [vectors[vocab[word]] / np.linalg.norm(vectors[vocab[word]]) for word in (a, b, c)]
    return [word for word, _ in most_similar(vectors, vocab, x - y + z, 7) if word not in (a, b, c)][:4]


if __name__ == '__main__':
    # Skip-gram
    paragraphs = [[word.lower() for word in words] for words in read_paragraphs(BOOKS[:6])]
    vocab = vocabulary(paragraphs, 5)
    counts = to_matrix(context_vectors(paragraphs, vocab, 4), len(vocab))
    one_hot = np.eye(len(vocab), dtype=np.float32)
    embeddings, losses = skip_gram(one_hot, counts, 50, 200, 2)
    for step in [1, 10, 100, 200]: print(f'step {step:>3}: loss {losses[step - 1]:.2f}')

    # Word Embeddings
    _, lsa_vectors = lsa(document_term_matrix(paragraphs, vocab), 50)
    for word in ['road', 'said', 'walked', 'green', 'dorothy']:
        print(f'{word}:')
        for name, vectors in [('LSA', lsa_vectors), ('Word2Vec', embeddings)]:
            found = most_similar(vectors, vocab, vectors[vocab[word]], 5)[1:]
            print(f'  {name:>8}:', '  '.join(f'{other:<{width}}  {similarity:.2f}' for (other, similarity), width in zip(found, [8, 9, 10, 12])))
        print()

    # Vector Arithmetic
    for a, b, c in [('uncle', 'man', 'woman'), ('boy', 'he', 'she'), ('king', 'man', 'woman')]:
        print(f"{f'{a} - {b} + {c}':>19}:", '  '.join(f'{word:<{width}}' for word, width in zip(analogy(embeddings, vocab, a, b, c), [5, 7, 10, 6])).rstrip())

    # Limitations
    pieces = [subwords(word) for word in vocab]
    piece_vocab = vocabulary(pieces, 1)
    X = document_term_matrix(pieces, piece_vocab)
    piece_embeddings, _ = skip_gram(X, counts, 50, 200, 2)
    word_embeddings = X @ piece_embeddings
    print(f'words: {X.shape[0]:,}, subwords: {X.shape[1]:,}')
    print()
    for word in ['riverbank', 'unhappily', 'sorcerers', 'magicians', 'swam']:
        vector = (document_term_matrix([subwords(word)], piece_vocab) @ piece_embeddings)[0]
        found = most_similar(word_embeddings, vocab, vector, 3)
        print(f'{word:>9}:', '  '.join(f'{other:<{width}}  {similarity:.2f}' for (other, similarity), width in zip(found, [8, 9, 11])))
