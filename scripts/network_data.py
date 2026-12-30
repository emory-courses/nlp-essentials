"""Build website/src/data/network.json for the animation of backpropagation in Neural Networks.

Trains the network of the page on its four sentences, with 3 hidden units, and saves what
happens to one sentence at the start, after one step and after 1,000 steps. Run from the
repository root:

    python -m scripts.network_data
"""
import json
from pathlib import Path

import numpy as np

from src.distributional_hypothesis import vocabulary
from src.latent_semantic_analysis import document_term_matrix
from src.neural_networks import relu, softmax, train_network

OUT = Path(__file__).resolve().parent.parent / 'website' / 'src' / 'data' / 'network.json'
SENTENCES = ['i love it', 'i hate it', 'i do not love it', 'i do not hate it']
WORDS = ['i', 'do', 'not', 'love', 'hate', 'it']  # the order in the drawing
SENTENCE, SIZE, SEED = 2, 3, 4


def numbers(values: np.ndarray) -> list:
    return (np.asarray(values, dtype=float).round(4) + 0.0).tolist()


def main():
    documents = [sentence.split() for sentence in SENTENCES]
    vocab = vocabulary(documents, 1)
    X, Y = document_term_matrix(documents, vocab), np.array([[1, 0], [0, 1], [0, 1], [1, 0]])
    order, states = [vocab[word] for word in WORDS], []
    for steps in [0, 1, 1000]:
        A, B = train_network(X, Y, SIZE, steps, SEED)
        sums = X @ A
        H = relu(sums)
        probs = softmax(H @ B)
        error = probs - Y
        states.append({
            'steps': steps, 'A': numbers(A[order]), 'B': numbers(B), 'sums': numbers(sums[SENTENCE]), 'hidden': numbers(H[SENTENCE]),
            'scores': numbers((H @ B)[SENTENCE]), 'probs': numbers(probs[SENTENCE]), 'error': numbers(error[SENTENCE]),
            'shares': numbers((error @ B.T * (H > 0))[SENTENCE]), 'positive': numbers(probs[:, 0]),
        })
    data = {'sentences': SENTENCES, 'sentence': SENTENCES[SENTENCE], 'words': WORDS, 'input': numbers(X[SENTENCE][order]), 'states': states}
    OUT.write_text(json.dumps(data, indent=1) + '\n', encoding='utf-8')
    print(f'{len(states)} states: {OUT}')


if __name__ == '__main__':
    main()
