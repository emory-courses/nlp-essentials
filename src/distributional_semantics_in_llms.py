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

from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from src.distributional_hypothesis import vocabulary
from src.latent_semantic_analysis import document_term_matrix
from src.ngram_models import BOOKS
from src.pattern_based_tokenization import tokenize_pattern


def read_passages(paths: list[Path], size: int) -> list[str]:
    passages = []
    for path in paths:
        lines = []
        for line in path.read_text(encoding='utf-8').splitlines():
            if line.strip(): lines.append(line)
            if len(' '.join(lines).split()) >= size:
                passages.append('\n'.join(lines))
                lines = []
        if lines: passages.append('\n'.join(lines))
    return passages


def to_words(text: str) -> list[str]:
    return [word.lower() for word in tokenize_pattern(text)]


def idf(counts: np.ndarray) -> np.ndarray:
    return np.log(len(counts) / (counts > 0).sum(axis=0))


def search(vectors: np.ndarray, query: np.ndarray, n: int) -> list[int]:
    similarities = vectors @ query / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(query))
    return np.argsort(-similarities)[:n].tolist()


def embed(client: OpenAI, texts: list[str]) -> np.ndarray:
    vectors = []
    for i in range(0, len(texts), 500):
        response = client.embeddings.create(model='text-embedding-3-small', input=texts[i:i + 500])
        vectors += [item.embedding for item in response.data]
    return np.array(vectors)


def answer(client: OpenAI, question: str, passages: list[str]) -> str:
    response = client.responses.create(
        model='gpt-6-luna',
        reasoning={'effort': 'none'},
        instructions='Answer the question in one sentence, using only the passages. If they do not have the answer, write "unknown".',
        input='\n\n'.join(['<passages>', *passages, '</passages>', question])
    )
    return response.output_text


if __name__ == '__main__':
    # Keyword Search
    passages = read_passages(BOOKS[:6], 150)
    documents = [to_words(passage) for passage in passages]
    vocab = vocabulary(documents, 1)
    counts = document_term_matrix(documents, vocab)
    weights = idf(counts)
    print(f'passages: {len(passages):,}, words in the vocabulary: {len(vocab):,}')
    for word in ['the', 'what', 'witch', 'wet', 'melting']: print(f'{word:>7}  {weights[vocab[word]]:.2f}')

    keywords = counts * weights
    words = list(vocab)
    for question in ['Who gave the Scarecrow his brains?', 'What happens when the Wicked Witch gets wet?']:
        query = document_term_matrix([to_words(question)], vocab)[0]
        print(question)
        for name, vectors, target in [('counts', counts, query), ('TF-IDF', keywords, query * weights)]:
            best = search(vectors, target, 1)[0]
            shares = vectors[best] * target / (vectors[best] @ target)
            print(f'{name:>7}: passage {best}', *[f'  {words[i]:<9}  {shares[i]:>3.0%}' for i in np.argsort(-shares)[:3]])
        print()

    # Embedding Models
    load_dotenv()
    client = OpenAI()
    vectors = embed(client, ['bird', 'baseball', 'A bat flew out of the cave.', 'He swung the bat and missed the ball.'])
    print('numbers per text:', vectors.shape[1])
    print(f"{'bird':>43} {'baseball':>9}")
    for sentence, vector in zip(['A bat flew out of the cave.', 'He swung the bat and missed the ball.'], vectors[2:]):
        print(f'{sentence:<37}  {vector @ vectors[0]:.2f} {vector @ vectors[1]:>9.2f}')

    # Semantic Search
    embeddings = embed(client, passages)
    question = 'What happens when the Wicked Witch gets wet?'
    best = search(embeddings, embed(client, [question])[0], 3)
    print('passages:', best)
    print('\n'.join(passages[best[0]].splitlines()[-3:]))

    # Retrieval-Augmented Generation
    for question in ['Who gave the Scarecrow his brains?', 'What happens when the Wicked Witch gets wet?']:
        query = document_term_matrix([to_words(question)], vocab)[0] * weights
        print(question)
        for name, found in [('keywords', search(keywords, query, 3)), ('embeddings', search(embeddings, embed(client, [question])[0], 3))]:
            print(f'{name:>10}:', answer(client, question, [passages[i] for i in found]))
        print()
