"""Build website/src/data/clusters.json for the animation of k-means in Distributional Semantics in LLMs.

Embeds 18 words with the model of the page, reduces each embedding to two numbers with SVD,
and saves every round of k-means on these points for two choices of the first centers. The
points are compared by their distance, because this is what the drawing shows. Run from the
repository root (it calls the OpenAI API, and costs much less than a cent):

    python -m scripts.cluster_data
"""
import json
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from src.distributional_semantics_in_llms import embed

OUT = Path(__file__).resolve().parent.parent / 'website' / 'src' / 'data' / 'clusters.json'
WORDS = ['green', 'blue', 'red', 'yellow', 'purple', 'white', 'lion', 'tiger', 'horse', 'cow', 'dog', 'mouse', 'afraid', 'angry', 'happy', 'sad', 'glad', 'sorry']
STARTS = [['happy', 'angry', 'cow'], ['blue', 'happy', 'white']]


def reduce(vectors: np.ndarray) -> np.ndarray:
    U, S, _ = np.linalg.svd(vectors - vectors.mean(axis=0), full_matrices=False)
    points = U[:, :2] * S[:2]
    # SVD may reverse a column, so always draw the animals on the right and the colors at the top
    return points * np.sign([points[WORDS.index('lion'), 0], points[WORDS.index('blue'), 1]])


def rounds(points: np.ndarray, start: list[str]) -> list[dict]:
    """The groups and the moved centers of each round, until no word changes its group."""
    centers, history = points[[WORDS.index(word) for word in start]], []
    while True:
        groups = np.linalg.norm(points[:, None] - centers, axis=2).argmin(axis=1).tolist()
        if history and groups == history[-1]['groups']: return history
        centers = np.array([points[np.array(groups) == i].mean(axis=0) for i in range(len(start))])
        history.append({'groups': groups, 'centers': centers.round(3).tolist()})


def main():
    load_dotenv()
    points = reduce(embed(OpenAI(), WORDS))
    runs = [{'start': start, 'rounds': rounds(points, start)} for start in STARTS]
    OUT.write_text(json.dumps({'words': WORDS, 'points': points.round(3).tolist(), 'runs': runs}) + '\n', encoding='utf-8')
    for run in runs:
        print(run['start'], len(run['rounds']), 'rounds')
        for i in range(3): print('  ', *[word for word, group in zip(WORDS, run['rounds'][-1]['groups']) if group == i])


if __name__ == '__main__':
    main()
