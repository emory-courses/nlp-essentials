"""Build website/src/data/training.json for the animation in Neural Networks.

Trains the softmax regression of the page on its two sentences, and saves the weights for the
positive class, the probabilities and the loss after a few numbers of steps, and the loss for
every weight of "love". Run from the repository root:

    python -m scripts.training_data
"""
import json
from pathlib import Path

import numpy as np

from src.distributional_hypothesis import vocabulary
from src.latent_semantic_analysis import document_term_matrix
from src.neural_networks import loss, softmax, train_softmax

OUT = Path(__file__).resolve().parent.parent / 'website' / 'src' / 'data' / 'training.json'
SENTENCES = ['i love it', 'i hate it']
STEPS = [0, 1, 2, 5, 10, 50, 200]


def main():
    documents = [sentence.split() for sentence in SENTENCES]
    vocab = vocabulary(documents, 1)
    X, Y = document_term_matrix(documents, vocab), np.array([[1, 0], [0, 1]])
    views = []
    for steps in STEPS:
        W = train_softmax(X, Y, steps)
        probs = softmax(X @ W)
        views.append({
            'steps': steps,
            'loss': round(float(loss(probs, Y)), 3),
            'weights': {word: round(float(W[vocab[word], 0]), 2) + 0.0 for word in ['i', 'love', 'hate', 'it']},
            'positive': [round(float(prob), 2) for prob in probs[:, 0]],
        })
    # In training, the weights of "hate" and of the negative class are always the opposite of this one
    curve = []
    for weight in np.linspace(0, 2.5, 51):
        W = np.zeros((len(vocab), 2))
        W[vocab['love']], W[vocab['hate']] = [weight, -weight], [-weight, weight]
        curve.append([round(float(weight), 2), round(float(loss(softmax(X @ W), Y)), 4)])
    OUT.write_text(json.dumps({'sentences': SENTENCES, 'views': views, 'curve': curve}, indent=1) + '\n', encoding='utf-8')
    print(f'{len(views)} views: {OUT}')


if __name__ == '__main__':
    main()
