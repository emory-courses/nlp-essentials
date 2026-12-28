"""Build the data behind the animation of the Beam Search page.

It repeats the search of `beam_search()` and also keeps the best candidates that were
dropped at each step. Run from the repository root:

    python -m scripts.beam_data
"""
import json
import math
from pathlib import Path

from src.beam_search import beam_search
from src.ngram_models import BOOKS, read_paragraphs
from src.trigram_model import Pair, Trigram, add_boundaries, trigram_estimation

OUT = Path(__file__).resolve().parent.parent / 'website' / 'src' / 'data' / 'beam.json'
START, K, STEPS, SHOWN = ('When', 'they'), 3, 9, 5


def words(pairs: list[Pair]) -> list[str]:
    return [pairs[0][0]] + [curr for _, curr in pairs]


def extend(trigrams: Trigram, beams: list[tuple[list[Pair], float]]) -> list[dict]:
    # `parent` is the index of the extended sequence; a complete sequence has no `next` probability.
    # The order (complete ones first) is that of beam_search(), so that equal scores are cut the same way.
    candidates = [{'pairs': pairs, 'score': score, 'parent': i, 'next': None} for i, (pairs, score) in enumerate(beams) if pairs[-1] not in trigrams]
    candidates += [{'pairs': pairs + [curr], 'score': score + math.log(prob), 'parent': i, 'next': prob}
                   for i, (pairs, score) in enumerate(beams) if pairs[-1] in trigrams
                   for curr, prob in trigrams[pairs[-1]].items()]
    return sorted(candidates, key=lambda c: c['score'], reverse=True)


def main():
    trigrams = trigram_estimation(add_boundaries(read_paragraphs(BOOKS[:6])))
    beams, steps = [([START], 0.0)], []
    for n in range(1, STEPS + 1):
        candidates = extend(trigrams, beams)
        steps.append({
            'beam': [{'words': words(pairs), 'score': score} for pairs, score in beams],
            'count': len(candidates),
            'candidates': [{'words': words(c['pairs']), 'score': c['score'], 'parent': c['parent'], 'next': c['next']} for c in candidates[:SHOWN]],
        })
        beams = [(c['pairs'], c['score']) for c in candidates[:K]]
        assert beams == beam_search(trigrams, START, n + 1, K), f'step {n} differs from beam_search()'
    OUT.write_text(json.dumps({'k': K, 'steps': steps}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{len(steps)} steps: {OUT}')


if __name__ == '__main__':
    main()
