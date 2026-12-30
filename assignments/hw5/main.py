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

import hashlib
import json
import sys
from collections.abc import Callable
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from src.distributional_hypothesis import context_vectors, vocabulary
from src.distributional_semantics_in_llms import embed, to_words
from src.latent_semantic_analysis import document_term_matrix, to_matrix
from src.neural_networks import train_softmax
from src.ngram_models import BOOKS, read_paragraphs
from src.subword_tokenization import merge, to_bytes, train
from src.tokenization_in_llms import TOKENIZER
from src.word2vec import skip_gram, subwords


# ------------------------------ Your code ------------------------------

def gpt_pieces(word: str) -> list[bytes]:
    """
    Splits a word into the tokens of the GPT tokenizer. TOKENIZER.encode() returns the ids of the tokens, and TOKENIZER.decode_single_token_bytes() the bytes of one id.
    :param word: A word in lowercase, without a space.
    :return: The tokens of the word with a space before it, as in the middle of a sentence. Example: 'riverbank' gives [b' river', b'bank'].
    """
    # TODO: Task 1
    return []


def bpe_pieces(word: str, merges: list[tuple[bytes, bytes]]) -> list[bytes]:
    """
    Splits a word into the tokens of our own BPE tokenizer, with to_bytes() and merge() from Subword Tokenization.
    :param word: A word in lowercase, without a space.
    :param merges: The merges to apply, in this order.
    :return: The tokens of the word with a space before it. Example: 'the' with the merges [(b'h', b'e'), (b' ', b't')] gives [b' t', b'he'].
    """
    # TODO: Task 1
    return []


def word_vectors(words: list[str], split: Callable[[str], list], piece_vocab: dict, piece_embeddings: np.ndarray) -> np.ndarray:
    """
    Makes the vectors of words from the embeddings of their pieces, as fastText does.
    :param words: The words, which can be new.
    :param split: The function that splits a word into its pieces. Example: split('riverbank').
    :param piece_vocab: The position of each known piece.
    :param piece_embeddings: The embedding of each known piece, one per row.
    :return: A matrix with one row per word: the sum of the embeddings of its pieces, divided by its length, so that the row has a length of 1. A piece that appears twice in a word counts twice, and unknown pieces are left out. If a word has no known piece, its row has only zeros.
    """
    # TODO: Task 1
    return np.zeros((0, 0))


MERGES = 1000  # TODO: Task 2; the number of merges of our BPE tokenizer: from 0 to 3,000


def neighbor_score(new_vectors: np.ndarray, vectors: np.ndarray, reference: np.ndarray, allowed: np.ndarray) -> float:
    """
    Measures how good the nearest neighbors of new words are. All vectors have a length of 1 or only zeros, so the dot product is the cosine similarity.
    :param new_vectors: The vectors of the new words, one per row.
    :param vectors: The vectors of the known words, one per row.
    :param reference: The similarity of each new word (row) with each known word (column) according to the embedding model of OpenAI.
    :param allowed: Whether each known word (column) may be the neighbor of each new word (row), as True or False.
    :return: The average over all new words of this number: find the allowed known word with the most similar vector, and take the similarity of the two words from the reference. A new word whose vector has only zeros has no neighbor and counts as 0.
    """
    # TODO: Task 2
    return 0.0


def text_vectors(documents: list[list[str]], vocab: dict[str, int], vectors: np.ndarray) -> np.ndarray:
    """
    Makes one vector for each text.
    :param documents: The texts, each as a list of words in lowercase.
    :param vocab: The position of each known word.
    :param vectors: The vector of each known word, one per row.
    :return: A matrix with one row per text: the average of the vectors of its words. A word that appears twice counts twice, and unknown words are left out. If a text has no known word, its row has only zeros.
    """
    # TODO: Task 3
    return np.zeros((0, 0))


def classify(X: np.ndarray, labels: np.ndarray, new_X: np.ndarray) -> np.ndarray:
    """
    Trains softmax regression on labeled texts with train_softmax() and STEPS steps, and predicts the labels of new texts. Every text belongs to one of CLASSES books.
    :param X: The vectors of the labeled texts, one per row.
    :param labels: The label of each of these texts, from 0 to CLASSES - 1.
    :param new_X: The vectors of the new texts, one per row.
    :return: The most probable label of each new text.
    """
    # TODO: Task 3
    return np.zeros(len(new_X), dtype=int)


# ------------------------------ Provided code: do not change ------------------------------

HOMEWORK = Path(__file__).resolve().parent
SIZE, SEED = 50, 2  # the settings of the page Word2Vec
STEPS, CLASSES = 1000, 6
MAX_MERGES = 3000
FIRST_MERGES = 1000  # the merges of our BPE tokenizer in Task 1
TITLES = ['The Wonderful Wizard of Oz', 'The Marvelous Land of Oz', 'Ozma of Oz', 'Dorothy and the Wizard in Oz', 'The Road to Oz', 'The Emerald City of Oz']
EXAMPLES = ['spirit', 'chapters', 'marchers', 'melodies', 'america', 'refugees', 'conquering', 'increasing', 'communicate', 'hollywood']
LABELED = [60, 300, 1500]  # how many labeled paragraphs the classifier gets
SPLITS = 3  # how often the paragraphs are divided at random into labeled and new ones


def table(header: list[str], rows: list[list], align: str = '---:') -> list[str]:
    return ['| ' + ' | '.join(map(str, row)) + ' |' for row in (header, ['---'] + [align] * (len(header) - 1), *rows)]


def load(name: str, key, make: Callable[[], np.ndarray]) -> np.ndarray:
    """
    Reads an array from the folder embeddings, or makes and saves it if it is not there or was made from something else.
    :param key: What the array is made from. It is compared through a short code.
    """
    path, code = HOMEWORK / f'embeddings/{name}.npz', hashlib.sha256(repr(key).encode()).hexdigest()
    if path.exists():
        saved = np.load(path)
        if str(saved['code']) == code: return saved['array']
    print(f'Preparing {name}')
    array = make()
    path.parent.mkdir(exist_ok=True)
    np.savez(path, code=code, array=array)
    return array


class Words:
    """
    The words of the first six books that appear at least five times (known), and the words of Tik-Tok of Oz that are not among them (new).
    """
    def __init__(self):
        self.paragraphs, tik_tok = [[[word.lower() for word in words] for words in read_paragraphs(paths)] for paths in (BOOKS[:6], BOOKS[6:])]
        self.vocab = vocabulary(self.paragraphs, 5)
        self.known = [self.is_word(word) for word in self.vocab]  # the known words that can be a neighbor
        self.names = [word for word in self.vocab if self.is_word(word)]
        self.new = [word for word in vocabulary(tik_tok, 1) if self.is_word(word) and word not in self.vocab]

    @staticmethod
    def is_word(word: str) -> bool:  # without punctuation marks, numbers and short words
        return word.isalpha() and len(word) > 3

    def merges(self) -> list[tuple[bytes, bytes]]:
        chunks = [f' {word}' for words in self.paragraphs for word in words]
        lines = load('merges', (MAX_MERGES, chunks), lambda: np.array([[a.hex(), b.hex()] for a, b in train(chunks, MAX_MERGES)]))
        return [(bytes.fromhex(a), bytes.fromhex(b)) for a, b in lines.tolist()]


class Model:
    """
    A skip-gram model whose input is the pieces of a word, trained on the first six books.
    """
    def __init__(self, name: str, words: Words, split: Callable[[str], list]):
        self.split = split
        self.pieces = [split(word) for word in words.vocab]
        if not all(self.pieces): sys.exit(f'Complete the function that splits a word into pieces first ({name}).')
        self.vocab = vocabulary(self.pieces, 1)
        def fit() -> np.ndarray:
            counts = to_matrix(context_vectors(words.paragraphs, words.vocab, 4), len(words.vocab))
            return skip_gram(document_term_matrix(self.pieces, self.vocab), counts, SIZE, 200, SEED)[0]
        self.embeddings = load(name, self.pieces, fit)
        self.vectors, self.new = self.vectors_of(list(words.vocab)), self.vectors_of(words.new)

    def vectors_of(self, words: list[str]) -> np.ndarray:
        vectors = word_vectors(words, self.split, self.vocab, self.embeddings)
        if np.shape(vectors) != (len(words), SIZE): sys.exit('Complete word_vectors() first.')
        return vectors


def bpe_model(words: Words, n: int) -> Model:
    merges = words.merges()[:n]
    return Model(f'bpe_{n}', words, lambda word: bpe_pieces(word, merges))


def text(piece: bytes) -> str:
    return piece.decode(errors='replace') if isinstance(piece, bytes) else f'{piece!r} (not bytes)'


def show(pieces: list[bytes]) -> str:
    return ' + '.join(text(piece).strip() for piece in pieces)


def task1() -> tuple[dict, list[str]]:
    """
    Compares four ways to split words into pieces, on the known and the new words.
    """
    words = Words()
    models = {
        'Word2Vec (whole words)': Model('word2vec', words, lambda word: [word]),
        'fastText (3 and 4 characters)': Model('fasttext', words, subwords),
        'GPT tokenizer': Model('gpt', words, gpt_pieces),
        f'Our BPE, {FIRST_MERGES:,} merges': bpe_model(words, FIRST_MERGES)
    }
    rows = [[name, f'{len(model.vocab):,}', f'{np.mean([len(pieces) == 1 for pieces in model.pieces]):.0%}', f'{model.new.any(axis=1).mean():.0%}'] for name, model in models.items()]
    lines = []
    for word in EXAMPLES:
        line = [word]
        for name, model in list(models.items())[1:]:
            vector = model.new[words.new.index(word)]
            neighbor = words.names[(model.vectors[words.known] @ vector).argmax()] if vector.any() else 'no vector'
            line.append(neighbor if name.startswith('fastText') else f'{neighbor} ({show(model.split(word))})')
        lines.append(line)

    # Examples for which the right results are known, to check each function on its own
    rng, tests = np.random.default_rng(5), ['riverbank', 'the', 'unhappily', 'café', 'banana', 'x']
    merges = [(b'a', b'n'), (b' ', b'b'), (b'h', b'e'), (b' ', b't'), (b' t', b'he'), (b'an', b'k'), (b'an', b'an')]
    checks = {
        'gpt_pieces': [[text(piece) for piece in gpt_pieces(word)] for word in tests],
        'bpe_pieces': [[text(piece) for piece in bpe_pieces(word, merges[:n])] for word in tests for n in (0, 3, 7)],
        'word_vectors': np.asarray(word_vectors(['abca', 'bxb', 'xyz', 'c'], list, {'a': 0, 'b': 1, 'c': 2}, rng.normal(size=(3, 4)))).tolist()
    }
    return {'rows': rows, 'checks': checks}, [
        *table(['Model', 'Different pieces', 'Known words with only one piece', 'New words with a vector'], rows), '',
        'The nearest neighbor of some new words, with the pieces of the word in parentheses:', '', *table(['New word', *list(models)[1:]], lines, '---')
    ]


def reference(client: OpenAI, words: Words) -> np.ndarray:
    """
    :return: the similarity of each new word with each known word that can be a neighbor, according to the embedding model.
    """
    new, known = [load(name, texts, lambda: embed(client, texts).astype(np.float32)) for name, texts in (('openai_new', words.new), ('openai_known', words.names))]
    return new @ known.T


def task2(client: OpenAI, tried: list[int]) -> tuple[dict, list[str]]:
    """
    Measures the nearest neighbors of the new words. The table has a row for each number of merges that you have tried.
    """
    if MERGES not in range(MAX_MERGES + 1): sys.exit(f'MERGES must be a number from 0 to {MAX_MERGES}.')
    words, tried = Words(), sorted({*tried, MERGES})
    similarities, every = reference(client, words), np.ones((len(words.new), len(words.names)), dtype=bool)
    different = np.array([[a[:3] != b[:3] for b in words.names] for a in words.new])
    rows, scores = [['A random word', '', f'{similarities.mean():.3f}', f'{similarities[different].mean():.3f}']], {}
    models = {'fastText': lambda: Model('fasttext', words, subwords), 'GPT tokenizer': lambda: Model('gpt', words, gpt_pieces)}
    models |= {f'Our BPE, {n:,} merges': lambda n=n: bpe_model(words, n) for n in tried}
    for name, make in models.items():
        model = make()
        scores[name] = [float(neighbor_score(model.new, model.vectors[words.known], similarities, allowed)) for allowed in (every, different)]
        chosen = ' (chosen)' if name == f'Our BPE, {MERGES:,} merges' else ''
        rows.append([name + chosen, f'{len(model.vocab):,}', *(f'{score:.3f}' for score in scores[name])])

    rng = np.random.default_rng(6)
    new, known = [values / np.linalg.norm(values, axis=1, keepdims=True) for values in (rng.normal(size=(12, 5)), rng.normal(size=(30, 5)))]
    zeros, similar, allowed = new * (np.arange(12) % 4 > 0)[:, None], rng.random((12, 30)), rng.random((12, 30)) > 0.5
    checks = {'neighbor_score': [float(neighbor_score(vectors, known, similar, mask)) for vectors, mask in ((new, allowed | True), (new, allowed), (zeros, allowed | True))]}
    return {'merges': MERGES, 'tried': tried, 'scores': scores, 'checks': checks}, table(['Model', 'Different pieces', 'Score, any neighbor', 'Score, neighbor with a different beginning'], rows)


def standardize(X: np.ndarray, new_X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """
    Gives every column an average of 0 and a similar range among the labeled texts, and every row a length of 1, so that the same learning rate fits all kinds of vectors.
    """
    mean, deviation = X.mean(axis=0), X.std(axis=0)
    X, new_X = [(values - mean) / np.where(deviation > 0, deviation, 1) for values in (X, new_X)]
    return X / np.linalg.norm(X, axis=1, keepdims=True), new_X / np.linalg.norm(new_X, axis=1, keepdims=True)


def task3(client: OpenAI) -> tuple[dict, list[str]]:
    """
    Guesses which of the first six books a paragraph comes from, with five kinds of vectors.
    """
    words = Words()
    texts = [(line.strip(), i) for i, path in enumerate(BOOKS[:6]) for line in path.read_text(encoding='utf-8').splitlines() if len(line.split()) >= 40]
    paragraphs, labels = [text for text, _ in texts], np.array([i for _, i in texts])
    documents = [to_words(text) for text in paragraphs]
    models = {'Word2Vec': Model('word2vec', words, lambda word: [word]), 'fastText': Model('fasttext', words, subwords), f'Our BPE, {MERGES:,} merges': bpe_model(words, MERGES)}
    kinds = {'Bag of words': document_term_matrix(documents, words.vocab)}
    kinds |= {name: text_vectors(documents, words.vocab, model.vectors) for name, model in models.items()}
    if any(np.shape(X) != (len(texts), SIZE) for X in list(kinds.values())[1:]): sys.exit('Complete text_vectors() first.')
    kinds['Embedding model'] = load('openai_paragraphs', paragraphs, lambda: embed(client, paragraphs).astype(np.float32))

    orders = [np.random.default_rng(seed).permutation(len(texts)) for seed in range(SPLITS)]
    rates = {}
    for name, X in kinds.items():
        print(f'Classifying with {name}')
        rates[name] = []
        for n in LABELED:
            right = []
            for order in orders:
                labeled, new = order[:n], order[max(LABELED):]
                old_X, new_X = standardize(X[labeled], X[new])
                right.append(np.mean(classify(old_X, labels[labeled], new_X) == labels[new]))
            rates[name].append(float(np.mean(right)))
    labeled = orders[0][:max(LABELED)]
    W = train_softmax(standardize(kinds['Bag of words'][labeled], kinds['Bag of words'][labeled])[0], np.eye(CLASSES)[labels[labeled]], STEPS)
    names = list(words.vocab)
    lines = [[title, ', '.join(names[j] for j in np.argsort(-W[:, i])[:6])] for i, title in enumerate(TITLES)]

    rng = np.random.default_rng(7)
    centers, truth, new_truth = rng.normal(size=(CLASSES, 8)), rng.integers(0, CLASSES, 60), rng.integers(0, CLASSES, 200)
    X, new_X = [centers[ids] + rng.normal(size=(len(ids), 8)) * 0.6 for ids in (truth, new_truth)]
    checks = {
        'text_vectors': np.asarray(text_vectors([['a', 'b', 'a'], ['c', 'x'], ['x']], {'a': 0, 'b': 1, 'c': 2}, rng.normal(size=(3, 4)))).tolist(),
        'classify': np.asarray(classify(X, truth, new_X)).tolist()
    }
    rows = [[name, *(f'{rate:.0%}' for rate in values)] for name, values in rates.items()]
    return {'rates': rates, 'checks': checks}, [
        *table(['Vectors', *(f'{n:,} labeled paragraphs' for n in LABELED)], rows), '',
        f'The words with the largest weights for each book, for the bag of words with {max(LABELED):,} labeled paragraphs:', '', *table(['Book', 'Words'], lines, '---')
    ]


def main(names: list[str]):
    """
    Runs the tasks, and saves their results in assignments/hw5/results.json and results.md.
    """
    tasks = ['task1', 'task2', 'task3']
    if not names or any(name not in tasks for name in names): sys.exit(f'Give the name of a task: {", ".join(tasks)}.')
    load_dotenv()
    path = HOMEWORK / 'results.json'
    results = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    for name in names:
        if name == 'task1': data, lines = task1()
        elif name == 'task2': data, lines = task2(OpenAI(max_retries=5, timeout=120), results.get(name, {}).get('data', {}).get('tried', []))
        else: data, lines = task3(OpenAI(max_retries=5, timeout=120))
        results[name] = {'data': data, 'lines': lines}
        print('\n'.join(['', *lines]))
        path.write_text(json.dumps(results, indent=1) + '\n', encoding='utf-8')
    sections = [line for name in tasks if name in results for line in ('', f'## Task {name[-1]}', '', *results[name]['lines'])]
    (HOMEWORK / 'results.md').write_text('\n'.join(['# Homework 5 Results', *sections]) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(sys.argv[1:])
