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
import re
import sys
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from src.distributional_hypothesis import vocabulary
from src.distributional_semantics_in_llms import embed, idf, search, to_words
from src.latent_semantic_analysis import document_term_matrix
from src.ngram_models import BOOKS


# ------------------------------ Your code ------------------------------

def split_passages(paragraphs: list[str], size: int) -> list[str]:
    """
    Splits a book into passages that overlap: each passage begins with the last paragraph of the one before it, so that a scene is less likely to be cut in two.
    :param paragraphs: The paragraphs of a book.
    :param size: A passage is complete as soon as it has at least this many words (the parts of a text between whitespace). The repeated paragraph counts too.
    :return: The passages, each with its paragraphs joined by a line break. Each one has at least one paragraph that is not in the passage before it, even if the repeated paragraph alone has enough words. The last one can be shorter. Example: ['a b', 'c', 'd e f'] with size 2 gives ['a b', 'a b\\nc', 'c\\nd e f'].
    """
    # TODO: Task 1
    return []


def find_passages(vectors: np.ndarray, queries: np.ndarray, n: int) -> list[list[int]]:
    """
    Searches for all questions at once. All embeddings have a length of 1, so the dot product is the cosine similarity.
    :param vectors: The embeddings of the passages, one per row.
    :param queries: The embeddings of the questions, one per row.
    :param n: The number of passages to find for each question.
    :return: For each question, the positions of the n most similar passages, the most similar one first.
    """
    # TODO: Task 1
    return []


def hit_rate(found: list[list[int]], right: list[set[int]], n: int) -> float:
    """
    :param found: For each question, the positions of the passages found, the best one first.
    :param right: For each question, the positions of all passages that have the answer.
    :param n: How many of the passages found count.
    :return: The share of questions with at least one right passage among the first n found.
    """
    # TODO: Task 1
    return 0.0


SIZE = 100  # TODO: Task 2; the smallest number of words in a passage: one of SIZES
COUNT = 1  # TODO: Task 2; the number of passages for each question: from 1 to 20


def build_prompt(question: str, passages: list[str], titles: list[str]) -> str:
    """
    :param question: The question of the user.
    :param passages: The passages found, the best one first.
    :param titles: The title of the book of each passage.
    :return: The text for GPT-6 Luna: each passage with its number (from 1) and its title in a line before it, such as "[1] Ozma of Oz", and the question after all passages. The parts are separated by an empty line.
    """
    # TODO: Task 2
    return ''


def choose_book(books: list[int]) -> int:
    """
    :param books: The number of the book of each passage found, the best passage first.
    :return: The book that most of the passages come from. If two books have the same number of passages, take the one whose first passage is better.
    """
    # TODO: Task 3
    return 0


def answer_question(books: list[int], ask_passages: Callable[[], str], ask_book: Callable[[int], str]) -> tuple[str, int]:
    """
    Asks with the passages first, and with a whole book only if the answer is "unknown" (in uppercase or lowercase, with or without a period, and with or without spaces around it).
    :param books: The number of the book of each passage found, the best passage first.
    :param ask_passages: Call ask_passages() to get the answer from the passages.
    :param ask_book: Call ask_book(book) to get the answer from a whole book. This costs much more, so call it only if you need it, and only once.
    :return: The final answer, and the number of the book that was sent, or 0 if none was.
    """
    # TODO: Task 3
    return '', 0


# ------------------------------ Provided code: do not change ------------------------------

ROOT = Path(__file__).resolve().parents[2]
HOMEWORK = ROOT / 'assignments/hw5'
PRICES = {'input': 0.10, 'cached': 0.01, 'write': 0.125, 'output': 0.50}  # US dollars per million tokens
SIZES = [50, 100, 200, 400]
HITS = [1, 3, 5, 10]
TITLES = {1: 'The Wonderful Wizard of Oz', 2: 'The Marvelous Land of Oz', 3: 'Ozma of Oz', 4: 'Dorothy and the Wizard in Oz', 5: 'The Road to Oz', 6: 'The Emerald City of Oz', 8: 'Tik-Tok of Oz'}
WHOLE_BOOK = ['a whole book (HW3)', 24, 'not tested', '$0.0570']  # our result of Homework 3
MAX_BOOKS = 25  # the most books that one run may send, so that a mistake in the code does not cost much

# The number of the book that has the answer, the question of Homework 3, the same question in other words, and what a correct answer contains (with | between two correct answers)
QUESTIONS = [
    (1, "What is the first name of Dorothy's uncle?", 'What is the farmer called who brings up the girl from Kansas?', 'Henry'),
    (1, 'What color do the Munchkins like best?', 'Which shade do the small people of the East prefer for their clothes and houses?', 'blue'),
    (1, 'What is the silk heart of the Tin Woodman stuffed with?', 'What is inside the present that the humbug puts into the chest of the metal man?', 'sawdust'),
    (1, 'What is the color of the country of the Winkies?', 'Which shade do the people of the West prefer?', 'yellow'),
    (2, 'Which boy turns out to be Princess Ozma?', 'Which lad learns that he was born a girl and should rule the land?', 'Tip|Tippetarius'),
    (2, 'Which old woman raised Tip?', 'Who is the guardian of the lad who builds a man with a pumpkin for a head?', 'Mombi'),
    (2, 'Who leads the Army of Revolt?', 'Which girl commands the soldiers with knitting needles?', 'Jinjur'),
    (2, 'What is the name of the professor in whose schoolhouse the Woggle-Bug lived?', 'Which teacher owned the classroom where the big insect got his education?', 'Nowitall'),
    (3, 'What was Billina the hen called before Dorothy renamed her?', 'Which name did the yellow bird have before the girl gave it a female one?', 'Bill'),
    (3, 'Which princess has thirty heads?', 'Which royal lady changes her face as others change their hats?', 'Langwidere'),
    (3, 'Which company made Tiktok?', 'Who manufactured the copper man with the clockwork?', 'Tinker'),
    (3, 'What was the name of the king of Ev who sold his family to the Nome King?', 'Which monarch traded his wife and children for a long life?', 'Evoldo'),
    (4, 'What is the last name of Zeb?', 'What is the surname of the boy who drives the buggy during the earthquake?', 'Hugson'),
    (4, "What is the name of Zeb's horse?", 'What is the bony old animal called that pulls the buggy?', 'Jim'),
    (4, 'What is the name of the Sorcerer of the Mangaboos?', 'Which magician of the vegetable people is covered with thorns?', 'Gwig'),
    (5, "Who is the Rainbow's daughter?", 'Which fairy danced too long on the ground, so that she could not return to the sky?', 'Polychrome'),
    (5, 'What is the short name of King Renard of Foxville?', 'What does the ruler of the foxes like to be called?', 'Dox'),
    (5, 'What is the name of the king of Dunkiton?', 'What is the ruler of the donkeys called?', 'Kik-a-bray'),
    (6, 'Which Nome general plans the invasion of the Emerald City?', 'Which officer of the underground people looks for allies to conquer the capital?', 'Guph'),
    (6, 'What is the title of the ruler of the Growleywogs?', 'What do the strongest allies of the underground people call their leader?', 'Gallipoot'),
    (8, "What is the name of Betsy Bobbin's mule?", 'What is the long-eared companion of the shipwrecked girl called?', 'Hank'),
    (8, 'What is the last name of Queen Ann of Oogaboo?', 'What is the surname of the young monarch who wants to conquer the world with an army of officers?', 'Soforth'),
    (8, 'What is the name of the dragon that Tititi-Hoochoo sends to punish Ruggedo?', 'Which huge beast is sent through the tube to punish the Metal Monarch?', 'Quox'),
    (8, 'What is the name of the Rose Princess?', 'What is the royal lady called who was picked from a bush of flowers?', 'Ozga')
]
WORDINGS = {'original': [item[1] for item in QUESTIONS], 'reworded': [item[2] for item in QUESTIONS]}
CLOSED = 'Write only the name or word that is asked for. If the text does not have the answer, write "unknown".'


def table(header: list[str], rows: list[list], align: str = '---:') -> list[str]:
    return ['| ' + ' | '.join(map(str, row)) + ' |' for row in (header, ['---'] + [align] * (len(header) - 1), *rows)]


def read_books() -> dict[int, list[str]]:
    return {int(path.stem.split('_')[0]): [line.strip() for line in path.read_text(encoding='utf-8').splitlines() if line.strip()] for path in BOOKS}


def cost(usage: dict[str, int]) -> float:  # without the cache, so that running a task again does not look cheaper
    return (PRICES['input'] * usage['input'] + PRICES['output'] * usage['output']) / 1_000_000


def book_cost(usage: dict[str, int], first: bool) -> float:  # the first request with a book saves it in the cache, and the others read it from there
    return (PRICES['write' if first else 'cached'] * usage['input'] + PRICES['output'] * usage['output']) / 1_000_000


def send(client: OpenAI, instructions: str, text: str) -> dict:
    response = client.responses.create(model='gpt-6-luna', reasoning={'effort': 'none'}, temperature=0, instructions=instructions, input=text, max_output_tokens=50)
    return {'answer': response.output_text.strip(), 'usage': {'input': response.usage.input_tokens, 'output': response.usage.output_tokens}}


def is_correct(answer: str, gold: str) -> bool:
    return re.search(rf'\b(?:{gold})\b', answer, re.IGNORECASE) is not None


class Library:
    """
    The passages of all books for one size, with their embeddings. These are saved in the folder embeddings, so that they are paid for only once.
    """
    def __init__(self, client: OpenAI, size: int):
        split = [(book, passage) for book, paragraphs in read_books().items() for passage in split_passages(paragraphs, size)]
        if not split: sys.exit('Complete split_passages() first.')
        self.books, self.passages = [book for book, _ in split], [passage for _, passage in split]
        self.vectors = self.load(client, f'passages_{size}', self.passages)
        self.queries = {name: self.load(client, name, questions) for name, questions in WORDINGS.items()}

    @staticmethod
    def load(client: OpenAI, name: str, texts: list[str]) -> np.ndarray:
        path = HOMEWORK / f'embeddings/{name}.npz'
        if path.exists():
            saved = np.load(path)
            if saved['texts'].tolist() == texts: return saved['vectors']
        print(f'Embedding {len(texts):,} texts ({name})')
        vectors = embed(client, texts).astype(np.float32)
        path.parent.mkdir(exist_ok=True)
        np.savez(path, texts=np.array(texts), vectors=vectors)
        return vectors

    def right(self) -> list[set[int]]:  # for each question, the passages of its book that have a correct answer
        return [{i for i, passage in enumerate(self.passages) if self.books[i] == book and is_correct(passage, gold)} for book, _, _, gold in QUESTIONS]


def keyword_search(library: Library, questions: list[str], n: int) -> list[list[int]]:
    documents = [to_words(passage) for passage in library.passages]
    vocab = vocabulary(documents, 1)
    counts = document_term_matrix(documents, vocab)
    weights = idf(counts)
    return [search(counts * weights, query * weights, n) for query in document_term_matrix([to_words(question) for question in questions], vocab)]


def task1(client: OpenAI) -> tuple[dict, list[str]]:
    """
    Compares keyword search and semantic search on both wordings of the questions, with passages of 100 words.
    """
    library = Library(client, 100)
    if not find_passages(library.vectors, library.queries['original'], 1): sys.exit('Complete find_passages() first.')
    right, rows, data, places = library.right(), [], {}, {}
    for name, questions in WORDINGS.items():
        for method, found in (('keywords', keyword_search(library, questions, max(HITS))), ('embeddings', find_passages(library.vectors, library.queries[name], max(HITS)))):
            rates = [hit_rate(found, right, n) for n in HITS]
            data[f'{name}, {method}'] = {'found': found, 'rates': rates}
            places[name, method] = [next((str(i) for i, passage in enumerate(ids, 1) if passage in right_ids), 'none') for ids, right_ids in zip(found, right)]
            rows.append([f'{name}, {method}', *(f'{rate:.0%}' for rate in rates)])

    # Examples for which the right results are known, to check each function on its own
    rng = np.random.default_rng(5)
    vectors, queries = rng.normal(size=(40, 8)), rng.normal(size=(6, 8))
    vectors, queries = [values / np.linalg.norm(values, axis=1, keepdims=True) for values in (vectors, queries)]
    ids = [[3, 1, 2], [4, 5, 6], [7, 8, 9], [1, 2, 3]]
    data['checks'] = {
        'split_passages': [[len(passage.split()) for passage in split_passages(paragraphs, size)] for size in SIZES for paragraphs in [read_books()[1]]] + [split_passages(['a b', 'c', 'd e f', 'g'], size) for size in range(1, 9)],
        'find_passages': find_passages(vectors, queries, 7),
        'hit_rate': [hit_rate(ids, [{2}, {5, 9}, {1}, {1, 3}], n) for n in (1, 2, 3)]
    }
    lines = [[question, answer.split('|')[0], places['reworded', 'keywords'][i], places['reworded', 'embeddings'][i]] for i, (_, _, question, answer) in enumerate(QUESTIONS)]
    return data, [
        *table(['Questions with the answer in the passages', *(f'first {n}' if n > 1 else 'first' for n in HITS)], rows), '',
        f'The first of the {max(HITS)} passages with the answer, for each reworded question:', '', *table(['Question', 'Answer', 'Keywords', 'Embeddings'], lines, '---')
    ]


def ask_passages(client: OpenAI, prompt: str) -> dict:
    return {'prompt': hash_text(prompt), **send(client, f'Answer the question from the passages of the Oz books. {CLOSED}', prompt)}


def hash_text(text: str) -> str:  # a short code that changes with the text
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def read_answers() -> dict:
    path = HOMEWORK / 'answers.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}


def write_answers(answers: dict):
    (HOMEWORK / 'answers.json').write_text(json.dumps(answers, indent=1) + '\n', encoding='utf-8')


def answer_all(client: OpenAI) -> tuple[Library, dict[str, list[list[int]]], dict[str, list[dict]]]:
    """
    Answers all questions with the passages found for SIZE and COUNT, or reads the answers if the same prompts were sent before.
    """
    if SIZE not in SIZES or COUNT not in range(1, 21): sys.exit(f'SIZE must be one of {SIZES}, and COUNT a number from 1 to 20.')
    library, answers, setting = Library(client, SIZE), read_answers(), f'{SIZE} words, {COUNT} passages'
    found = {name: find_passages(library.vectors, library.queries[name], COUNT) for name in WORDINGS}
    if not all(found.values()): sys.exit('Complete find_passages() first.')
    prompts = {name: [build_prompt(question, [library.passages[i] for i in ids], [TITLES[library.books[i]] for i in ids]) for question, ids in zip(questions, found[name])] for name, questions in WORDINGS.items()}
    if not all(prompt for items in prompts.values() for prompt in items): sys.exit('Complete build_prompt() first.')
    saved = answers.get(setting, {})
    if any([item['prompt'] for item in saved.get(name, [])] != [hash_text(prompt) for prompt in items] for name, items in prompts.items()):
        print(f'Asking GPT-6 Luna with {setting}')
        with ThreadPoolExecutor(8) as pool:
            answers[setting] = {name: list(pool.map(lambda prompt: ask_passages(client, prompt), items)) for name, items in prompts.items()}
        write_answers(answers)
    return library, found, answers[setting]


def count_correct(answers: list[str]) -> int:
    return sum(is_correct(answer, gold) for answer, (*_, gold) in zip(answers, QUESTIONS))


def task2(client: OpenAI) -> tuple[dict, list[str]]:
    """
    Answers all questions with your passages. The table has a row for each setting that you have tried.
    """
    answer_all(client)
    rows = [WHOLE_BOOK]
    settings = {setting: items for setting, items in read_answers().items() if setting != 'books'}
    for setting, items in settings.items():
        correct = [count_correct([item['answer'] for item in items[name]]) for name in WORDINGS]
        rows.append([setting + (' (chosen)' if setting == f'{SIZE} words, {COUNT} passages' else ''), *correct, f'${sum(cost(item["usage"]) for item in items["original"]):.4f}'])
    chosen = settings[f'{SIZE} words, {COUNT} passages']
    wrong = [[name, question, item['answer'], gold.split('|')[0]] for name, questions in WORDINGS.items() for question, item, (*_, gold) in zip(questions, chosen[name], QUESTIONS) if not is_correct(item['answer'], gold)]
    checks = {'build_prompt': [build_prompt('Who?', ['One\nline', 'Two'], ['A', 'B']), build_prompt('What?', ['One'], ['C'])]}
    data = {'size': SIZE, 'count': COUNT, 'rows': rows, 'checks': checks}
    return data, [*table(['Sent for each question', 'Correct, original (of 24)', 'Correct, reworded (of 24)', 'Cost, original'], rows), '', 'Wrong answers with your setting:', '', *table(['Wording', 'Question', 'Answer', 'Correct answer'], wrong, '---')]


def task3(client: OpenAI) -> tuple[dict, list[str]]:
    """
    Answers all questions again with answer_question(), which sends a whole book if the passages do not have the answer.
    """
    library, found, first = answer_all(client)
    answers = read_answers()
    saved, texts = answers.setdefault('books', {}), {book: '\n'.join(paragraphs) for book, paragraphs in read_books().items()}

    limit = len(saved) + MAX_BOOKS

    def run(name: str, i: int) -> dict:
        question, sent = WORDINGS[name][i], []
        def ask_book(book: int) -> str:
            key = f'{book}: {question}'
            if key not in saved:
                if len(saved) >= limit: raise RuntimeError('answer_question() sends too many books.')
                saved[key] = send(client, f'Answer the question from the text of the book. {CLOSED}\n\n<book>\n{texts[book]}\n</book>', question)
            sent.append((book, saved[key]['usage']))
            return saved[key]['answer']
        final, book = answer_question([library.books[j] for j in found[name][i]], lambda: first[name][i]['answer'], ask_book)
        return {'answer': final, 'book': book, 'sent': sent}

    rows, lines, data = [], [], {}
    for name in WORDINGS:
        try:
            with ThreadPoolExecutor(4) as pool: final = list(pool.map(lambda i: run(name, i), range(len(QUESTIONS))))
        finally:
            write_answers(answers)
        seen = set()
        for item, before in zip(final, first[name]):
            item['cost'] = cost(before['usage'])
            for book, usage in item.pop('sent'):
                item['cost'] += book_cost(usage, book not in seen)
                seen.add(book)
        data[name] = final
        rows += [
            [f'{name}, passages only', count_correct([item['answer'] for item in first[name]]), 0, f'${sum(cost(item["usage"]) for item in first[name]):.4f}'],
            [f'{name}, with a book after "unknown"', count_correct([item['answer'] for item in final]), sum(item['book'] > 0 for item in final), f'${sum(item["cost"] for item in final):.4f}']
        ]
        for question, before, after, (book, _, _, gold) in zip(WORDINGS[name], first[name], final, QUESTIONS):
            if after['book'] or not is_correct(after['answer'], gold): lines.append([question, before['answer'], after['book'] or 'none', after['answer'], f'{gold.split("|")[0]} (book {book})'])

    log = []
    examples = [([1, 2, 2, 3], ' Unknown. '), ([4, 1, 1, 4], 'unknown'), ([5], 'The Unknown Man'), ([3, 6, 6], 'Hank')]
    results = [list(answer_question(books, lambda: reply, lambda book: log.append(book) or f'answer from book {book}')) for books, reply in examples]
    data['checks'] = {'choose_book': [choose_book(books) for books in ([1, 2, 2, 3], [4, 1, 1, 4], [8, 3], [5], [6, 3, 3, 6, 1])], 'answer_question': [results, log]}
    return data, [*table(['Plan', 'Correct (of 24)', 'Books sent', 'Cost'], rows), '', 'Questions with a book, or with a wrong final answer:', '', *table(['Question', 'Answer from the passages', 'Book sent', 'Final answer', 'Correct answer'], lines, '---')]


def main(names: list[str]):
    """
    Runs the tasks, and saves their results in assignments/hw5/results.json and results.md.
    """
    tasks = {'task1': task1, 'task2': task2, 'task3': task3}
    if not names or any(name not in tasks for name in names): sys.exit(f'Give the name of a task: {", ".join(tasks)}.')
    load_dotenv()
    path = HOMEWORK / 'results.json'
    results = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    for name in names:
        data, lines = tasks[name](OpenAI(max_retries=5, timeout=120))
        results[name] = {'data': data, 'lines': lines}
        print('\n'.join(['', *lines]))
    path.write_text(json.dumps(results, indent=1) + '\n', encoding='utf-8')
    sections = [line for name in tasks if name in results for line in ('', f'## Task {name[-1]}', '', *results[name]['lines'])]
    (HOMEWORK / 'results.md').write_text('\n'.join(['# Homework 5 Results', *sections]) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(sys.argv[1:])
