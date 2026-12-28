"""Build the data behind the animation of the Subword Tokenization page.

It repeats the first merges of `train()` on the article, and also keeps the most frequent
pairs and a few example words before each merge, and after the last one. Run from the repository root:

    python -m scripts.bpe_data
"""
import json
from collections import Counter
from pathlib import Path

from src.subword_tokenization import merge, pre_tokenize, to_bytes, train

OUT = Path(__file__).resolve().parent.parent / 'website' / 'src' / 'data' / 'bpe.json'
WORDS = [' university', ' winners', ' operates', ' alumni', ' other', ' Emory']  # chunks of the article
STEPS, SHOWN = 10, 6


def main():
    chunks = pre_tokenize(Path('dat/emory-wiki.txt').read_text(encoding='utf-8'))
    counts = Counter(chunks)
    splits = {chunk: to_bytes(chunk) for chunk in counts}
    text = lambda tokens: [token.decode() for token in tokens]

    steps = []
    for best in train(chunks, STEPS) + [None]:  # None: the state after the last merge
        pairs = Counter()
        for chunk, tokens in splits.items():
            for pair in zip(tokens, tokens[1:]): pairs[pair] += counts[chunk]
        top = pairs.most_common(SHOWN)
        steps.append({
            'pairs': [{'pair': text(pair), 'count': count} for pair, count in top],
            'words': [text(splits[word]) for word in WORDS],
        })
        if best is None: break
        assert top[0][0] == best, f'merge {len(steps)} differs from train()'
        splits = {chunk: merge(tokens, best) for chunk, tokens in splits.items()}
    OUT.write_text(json.dumps({'steps': steps}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{len(steps) - 1} merges: {OUT}')


if __name__ == '__main__':
    main()
