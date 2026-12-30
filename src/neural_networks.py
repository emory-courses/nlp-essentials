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

from src.distributional_hypothesis import vocabulary
from src.latent_semantic_analysis import document_term_matrix


def softmax(scores: np.ndarray) -> np.ndarray:
    exp = np.exp(scores - scores.max(axis=1, keepdims=True))
    return exp / exp.sum(axis=1, keepdims=True)


def loss(probs: np.ndarray, Y: np.ndarray) -> float:
    return -np.log((probs * Y).sum(axis=1)).mean()


RATE = 0.5


def train_softmax(X: np.ndarray, Y: np.ndarray, steps: int) -> np.ndarray:
    W = np.zeros((X.shape[1], Y.shape[1]))
    for _ in range(steps):
        error = softmax(X @ W) - Y
        W -= RATE * X.T @ error / len(X)
    return W


def relu(values: np.ndarray) -> np.ndarray:
    return np.maximum(values, 0)


def train_network(X: np.ndarray, Y: np.ndarray, size: int, steps: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(X.shape[1], size))
    B = rng.normal(size=(size, Y.shape[1]))
    for _ in range(steps):
        H = relu(X @ A)
        error = softmax(H @ B) - Y
        gradient_B = H.T @ error / len(X)
        gradient_A = X.T @ (error @ B.T * (H > 0)) / len(X)
        A -= RATE * gradient_A
        B -= RATE * gradient_B
    return A, B


if __name__ == '__main__':
    # Softmax Regression
    sentences = ['i love it', 'i hate it']
    documents = [sentence.split() for sentence in sentences]
    vocab = vocabulary(documents, 1)
    X = document_term_matrix(documents, vocab)
    W = np.array([[0, 1.5], [0, 0], [0, 0], [1.5, 0]])
    print('words: ', list(vocab))
    print('scores:', (X @ W).tolist())
    print('probs: ', softmax(X @ W).round(2).tolist())

    # Training
    Y = np.array([[1, 0], [0, 1]])
    print(f"{'step':>4} {'loss':>6} {'P(positive | i love it)':>24} {'weight of love':>15}")
    for steps in [0, 1, 10, 200]:
        W = train_softmax(X, Y, steps)
        probs = softmax(X @ W)
        print(f"{steps:>4} {loss(probs, Y):>6.3f} {probs[0, 0]:>24.2f} {W[vocab['love'], 0]:>15.2f}")

    # Hidden Layer
    sentences = ['i love it', 'i hate it', 'i do not love it', 'i do not hate it']
    documents = [sentence.split() for sentence in sentences]
    X = document_term_matrix(documents, vocabulary(documents, 1))
    Y = np.array([[1, 0], [0, 1], [0, 1], [1, 0]])
    regression = softmax(X @ train_softmax(X, Y, 2000))
    A, B = train_network(X, Y, 8, 1000, 0)
    network = softmax(relu(X @ A) @ B)
    print(f"{'P(positive)':<16} {'softmax regression':>18} {'hidden layer':>13}")
    for sentence, a, b in zip(sentences, regression, network): print(f'{sentence:<16} {a[0]:>18.2f} {b[0]:>13.2f}')
