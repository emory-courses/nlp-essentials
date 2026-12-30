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

import math
from collections import Counter

from src.ngram_models import BOOKS, read_paragraphs


def vocabulary(documents: list[list[str]], least: int) -> dict[str, int]:
    counts = Counter(word for words in documents for word in words)
    kept = sorted(word for word, count in counts.items() if count >= least)
    return {word: i for i, word in enumerate(kept)}


def bag_of_words(words: list[str], vocab: dict[str, int]) -> Counter[int]:
    return Counter(vocab[word] for word in words if word in vocab)


def context_vectors(paragraphs: list[list[str]], vocab: dict[str, int], size: int) -> list[Counter[int]]:
    vectors = [Counter() for _ in vocab]
    for words in paragraphs:
        for i, word in enumerate(words):
            neighbors = words[max(0, i - size):i] + words[i + 1:i + 1 + size]
            if word in vocab: vectors[vocab[word]].update(bag_of_words(neighbors, vocab))
    return vectors


def cosine(a: Counter[int], b: Counter[int]) -> float:
    dot = sum(count * b[i] for i, count in a.items())
    return dot / (math.hypot(*a.values()) * math.hypot(*b.values()))


def nearest(vectors: list[Counter[int]], vocab: dict[str, int], target: Counter[int], n: int) -> list[tuple[str, float]]:
    similarities = Counter({word: cosine(vector, target) for word, vector in zip(vocab, vectors)})
    return similarities.most_common(n)


if __name__ == '__main__':
    # Text as Vectors
    paragraphs = [[word.lower() for word in words] for words in read_paragraphs(BOOKS[:6])]
    vocab = vocabulary(paragraphs, 5)
    print(f'paragraphs: {len(paragraphs):,}, words in the vocabulary: {len(vocab):,}')

    words = paragraphs[615]
    i = words.index('road')
    bag = bag_of_words(words, vocab)
    one_hot = bag_of_words(['road'], vocab)
    context = bag_of_words(words[i - 2:i] + words[i + 1:i + 3], vocab)
    print(' '.join(words))
    print('one-hot:', dict(one_hot))
    print('context:', dict(context))
    print()
    print(f"{'position':>8} {'word':>8} {'bag':>4} {'one-hot':>8} {'context':>8}")
    for word in dict.fromkeys(words):
        j = vocab[word]
        print(f'{j:>8} {word:>8} {bag[j]:>4} {one_hot[j]:>8} {context[j]:>8}')
    print(f'the other {len(vocab) - len(bag):,} positions are 0 in all three')

    # Context Vectors
    contexts = context_vectors(paragraphs, vocab, 2)
    neighbors = ['the', ',', 'along', 'yellow', 'of', 'ev']
    print(' ' * 5, *[f'{other:>7}' for other in neighbors])
    for word in ['road', 'path', 'queen']:
        print(f'{word:>5}', *[f'{contexts[vocab[word]][vocab[other]]:>7}' for other in neighbors])

    # Cosine Similarity
    print(f"{'':>14} {'distance':>9} {'cosine':>7}")
    for a, b in [('path', 'road'), ('path', 'three')]:
        x, y = contexts[vocab[a]], contexts[vocab[b]]
        distance = math.hypot(*[x[i] - y[i] for i in x | y])
        print(f'{a} and {b:<5} {distance:>9.1f} {cosine(x, y):>7.2f}')

    for word in ['road', 'said', 'she', 'river']:
        found = nearest(contexts, vocab, contexts[vocab[word]], 5)[1:]
        print(f'{word:>5}:', '  '.join(f'{other:<9}  {similarity:.2f}' for other, similarity in found))
