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
from dotenv import load_dotenv
from openai import OpenAI

from src.distributional_hypothesis import context_vectors, vocabulary
from src.latent_semantic_analysis import document_term_matrix, to_matrix
from src.neural_networks import softmax, train_softmax
from src.ngram_models import BOOKS, read_paragraphs
from src.pattern_based_tokenization import tokenize_pattern
from src.word2vec import analogy, skip_gram


def embed(client: OpenAI, texts: list[str]) -> np.ndarray:
    vectors = []
    for i in range(0, len(texts), 2000):
        response = client.embeddings.create(model='text-embedding-3-small', input=texts[i:i + 2000])
        vectors += [item.embedding for item in response.data]
    return np.array(vectors)


def to_words(text: str) -> list[str]:
    return [word.lower() for word in tokenize_pattern(text)]


def average(vectors: np.ndarray, vocab: dict[str, int], text: str) -> np.ndarray:
    mean = np.mean([vectors[vocab[word]] for word in to_words(text) if word in vocab], axis=0)
    return mean / np.linalg.norm(mean)


def kmeans(vectors: np.ndarray, k: int, rounds: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    centers = vectors[rng.choice(len(vectors), k, replace=False)]
    for _ in range(rounds):
        groups = (vectors @ centers.T).argmax(axis=1)
        for i in range(k):
            if (groups == i).any(): centers[i] = vectors[groups == i].mean(axis=0)
        centers /= np.linalg.norm(centers, axis=1, keepdims=True)
    return groups, centers


if __name__ == '__main__':
    # Text Embeddings
    load_dotenv()
    client = OpenAI()
    sentences = ['A bat flew out of the cave.', 'He swung the bat and missed the ball.']
    bird, baseball, *vectors = embed(client, ['bird', 'baseball', *sentences])
    print('numbers per text:', len(bird))
    print(f"{'':<37}  {'bird':>4}  {'baseball':>8}")
    for sentence, vector in zip(sentences, vectors): print(f'{sentence:<37}  {vector @ bird:.2f}  {vector @ baseball:>8.2f}')

    paragraphs = [[word.lower() for word in words] for words in read_paragraphs(BOOKS[:6])]
    vocab = vocabulary(paragraphs, 5)
    counts = to_matrix(context_vectors(paragraphs, vocab, 4), len(vocab))
    word2vec, _ = skip_gram(np.eye(len(vocab), dtype=np.float32), counts, 50, 200, 2)
    embeddings = embed(client, list(vocab))
    print(f"{'':>19}  {'Word2Vec':<8}  embedding model")
    for a, b, c in [('uncle', 'man', 'woman'), ('boy', 'he', 'she'), ('king', 'man', 'woman')]:
        by_word2vec = analogy(word2vec, vocab, a, b, c)
        by_model = analogy(embeddings, vocab, a, b, c)
        print(f"{f'{a} - {b} + {c}':>19}  {by_word2vec[0]:<8}  {'  '.join(by_model[:3])}")

    # Semantic Similarity
    def compare(text: str, others: list[str]):
        vector, *vectors = embed(client, [text, *others])
        print(f'{text:<32}  average  embedding model')
        for other, v in zip(others, vectors):
            print(f'  {other:<30}  {average(word2vec, vocab, text) @ average(word2vec, vocab, other):>7.2f}  {vector @ v:>15.2f}')
        print()

    compare('The dog chased the cat.', ['A puppy ran after a kitten.', 'The king sat on his throne.', 'The cat chased the dog.', 'The cat was chased by the dog.'])
    compare('I love it.', ['It is wonderful.', 'I hate it.'])

    # Classification
    positive = ['I love this movie.', 'What a wonderful story.', 'The acting was excellent.', 'I enjoyed every minute.']
    negative = ['I hate this movie.', 'What a terrible story.', 'The acting was awful.', 'I regret every minute.']
    training = positive + negative
    Y = np.array([[1, 0]] * 4 + [[0, 1]] * 4)
    reviews = [
        'It moved me to tears.', 'My kids laughed the whole time.', 'A masterpiece from beginning to end.', 'Me encantó la película.',
        'It was a waste of money.', 'I fell asleep after ten minutes.', 'The plot makes no sense.', 'Qué aburrimiento.',
        'I did not love it.', 'I did not hate it.'
    ]
    review_vocab = vocabulary([to_words(text) for text in training], 1)
    bags, new_bags = [document_term_matrix([to_words(text) for text in texts], review_vocab) for texts in (training, reviews)]
    X, new_X = embed(client, training), embed(client, reviews)
    by_words = softmax(new_bags @ train_softmax(bags, Y, 1000))
    by_model = softmax(new_X @ train_softmax(X, Y, 1000))
    print(f"{'P(positive)':<36}  bag of words  embedding model")
    for text, a, b in zip(reviews, by_words, by_model): print(f'{text:<36}  {a[0]:>12.2f}  {b[0]:>15.2f}')

    # Clustering
    vocab = vocabulary(paragraphs, 20)
    words, vectors = list(vocab), embed(client, list(vocab))
    print(f'words: {len(words):,}')
    for seed in [0, 3]:
        groups, centers = kmeans(vectors, 30, 20, seed)
        print(f'\nseed {seed}:')
        for word in ['green', 'afraid', 'witch']:
            i = groups[vocab[word]]
            members = [words[j] for j in np.argsort(-vectors @ centers[i]) if groups[j] == i]
            print(f"  {word:>6}: {len(members):>2} words  {'  '.join(members[:7])}")
