"""Build the data behind the sliders of the Sampling page.

It saves how often each word follows four pairs of words in the training text, from which
the page calculates the probabilities. Run from the repository root:

    python -m scripts.sampling_data
"""
import json
from collections import Counter
from pathlib import Path

from src.ngram_models import BOOKS, read_paragraphs, top
from src.trigram_model import add_boundaries, trigram_estimation

OUT = Path(__file__).resolve().parent.parent / 'website' / 'src' / 'data' / 'sampling.json'
STARTS = [('"', 'said'), ('looked', 'at'), ('the', 'Emerald'), ('of', 'the')]


def main():
    training = add_boundaries(read_paragraphs(BOOKS[:6]))
    trigrams = trigram_estimation(training)
    totals = Counter(pair for words in training for pair in zip(words[:-1], words[1:-1]))  # pairs that something follows
    data = []
    for start in STARTS:
        words = [[curr, round(prob * totals[start])] for (_, curr), prob in top(trigrams[start], len(trigrams[start]))]
        assert sum(count for _, count in words) == totals[start]
        data.append({'start': ' '.join(start), 'words': words})
    OUT.write_text(json.dumps(data, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'{len(data)} pairs: {OUT}')


if __name__ == '__main__':
    main()
