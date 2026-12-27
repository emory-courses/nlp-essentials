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
__author__ = 'Jinho D. Choi'

import json
import re
import sys
from collections import Counter
from functools import cache
from pathlib import Path

import tiktoken

from src.subword_tokenization import merge, pre_tokenize, to_bytes, train

GPT = tiktoken.get_encoding('o200k_base')


@cache  # remember the result, because the same long text is counted many times
def gpt_tokens(text: str) -> int:
    return len(GPT.encode(text))


# US dollars per million input tokens of GPT-6 Luna: ordinary input, cached input, and cache write (30 minutes)
PRICES = {'input': 0.10, 'cached': 0.01, 'write': 0.125}
LONG = 272_000  # with more input tokens than this, all three prices of the request are twice as high
MIN_CACHED = 1024  # a shorter prefix is not cached


# ------------------------------ Your code ------------------------------

def count_tokens(merges: list[tuple[bytes, bytes]], text: str) -> Counter[bytes]:
    """
    Counts the tokens that BPE gives for a text. The result is the same as Counter(tokenize_bpe(merges, text)), but each distinct chunk is split only once.
    :param merges: The merges that train() returns.
    :param text: The text to tokenize.
    :return: How many times each token appears in the text.
    """
    # TODO: Task 1
    return Counter()


def compare_words(merges: list[tuple[bytes, bytes]], words: list[str]) -> dict[str, tuple[int, int]]:
    """
    :param merges: The merges that train() returns.
    :param words: Distinct words, each with the space before it (e.g., ' Dorothy').
    :return: For each word, its number of tokens with your tokenizer and with GPT.
    """
    # TODO: Task 2
    return {}


INSTRUCTIONS = ''  # TODO: Task 3


def build_messages(books: str, question: str) -> list[dict[str, str]]:
    """
    :param books: The text of one or more books.
    :param question: The question to answer from the books.
    :return: The messages of one request, with INSTRUCTIONS, the books and the question. Each message has a role ('developer' or 'user') and its content.
    """
    # TODO: Task 3
    return []


def cached_tokens(messages: list[dict[str, str]], earlier: list[dict[str, str]]) -> int:
    """
    :param messages: The messages of a request.
    :param earlier: The messages of an earlier request.
    :return: The number of tokens in the messages at the beginning that are the same in both requests, or 0 if there are fewer than MIN_CACHED.
    """
    # TODO: Task 3
    return 0


def request_cost(total: int, cached: int, written: int) -> float:
    """
    :param total: The number of all input tokens of a request.
    :param cached: How many of them are read from the cache.
    :param written: How many of them are written to the cache.
    :return: The input cost of the request in US dollars.
    """
    # TODO: Task 3
    return 0


# ------------------------------ Provided code: do not change ------------------------------

ROOT = Path(__file__).resolve().parents[2]
HOMEWORK = ROOT / 'assignments/hw2'
SIZES = [500, 1000, 2000]  # numbers of merges
BOOKS = [path.read_text(encoding='utf-8') for path in sorted((ROOT / 'dat/oz').glob('*.txt'))]
TEXTS = {'Tik-Tok of Oz': BOOKS[6], 'emory-wiki.txt': (ROOT / 'dat/emory-wiki.txt').read_text(encoding='utf-8')}

# The number of the book that has the answer, and the question
QUESTIONS = [
    (1, 'Why is the Tin Woodman made of tin?'),
    (3, 'What is Tiktok, and what does he need to keep going?'),
    (6, 'Why do Uncle Henry and Aunt Em have to leave their farm?'),
    (5, 'What does the Love Magnet do for the Shaggy Man?'),
    (3, 'What does Billina have that the Nome King is afraid of?'),
    (1, 'What does the Wizard use for the brains of the Scarecrow?'),
    (6, 'How does the Nome King plan to get into the Emerald City?'),
    (5, 'Who is Polychrome, and how did she get lost?'),
    (1, 'What happens when Dorothy throws water on the Wicked Witch of the West?'),
    (3, 'What has the Nome King done to the royal family of Ev?'),
    (5, 'What is celebrated in the Emerald City at the end of the journey?'),
    (6, 'How does Glinda protect the Land of Oz at the end?')
]


def table(header: list[str], rows: list[list]) -> list[str]:
    return ['| ' + ' | '.join(map(str, row)) + ' |' for row in (header, ['---'] + ['---:'] * (len(header) - 1), *rows)]


def task1() -> tuple[dict, list[str]]:
    """
    Trains the tokenizer on the first six books, saves its merges, and counts the tokens of two other texts.
    """
    print(f'Training {SIZES[-1]} merges on six books. This can take a minute.')
    merges = train([chunk for book in BOOKS[:6] for chunk in pre_tokenize(book)], SIZES[-1])
    (HOMEWORK / 'merges.json').write_text(json.dumps([[a.decode(), b.decode()] for a, b in merges]), encoding='utf-8')

    counts = {name: {n: count_tokens(merges[:n], text) for n in SIZES} for name, text in TEXTS.items()}
    data = {name: {n: [c.total(), len(c)] for n, c in sizes.items()} for name, sizes in counts.items()}
    rows = [[name, *(f'{total:,}' for total, _ in sizes.values()), f'{gpt_tokens(TEXTS[name]):,}'] for name, sizes in data.items()]
    longest = sorted(counts['Tik-Tok of Oz'][SIZES[-1]], key=len, reverse=True)[:10]
    return data, [*table(['Tokens', *(f'{n:,} merges' for n in SIZES), 'GPT'], rows), '', 'Longest tokens in Tik-Tok of Oz: ' + ', '.join(repr(token.decode()) for token in longest)]


def task2() -> tuple[dict, list[str]]:
    """
    Compares how the two tokenizers split the words of each text.
    """
    path = HOMEWORK / 'merges.json'
    if not path.exists(): sys.exit('Run Task 1 first, because Task 2 uses its merges.')
    merges = [(a.encode(), b.encode()) for a, b in json.loads(path.read_text(encoding='utf-8'))]
    data, rows, lines = {}, [], []
    for name, text in TEXTS.items():
        words = Counter(re.findall(r' [A-Za-z]+', text))
        data[name] = result = compare_words(merges, list(words))
        whole = [sum(words[word] for word, pair in result.items() if pair[i] == 1) / words.total() for i in (0, 1)]
        rows.append([name, *(f'{share:.0%}' for share in whole)])
        for title, i in (('only your tokenizer', 0), ('only GPT', 1)):
            found = sorted((word for word, pair in result.items() if pair[i] == 1 < pair[1 - i]), key=lambda word: -words[word])
            lines += ['', f'{name}, kept whole by {title}: ' + (', '.join(f'{word.strip()} ({max(result[word])})' for word in found[:25]) or 'none')]
    return data, [*table(['Words kept whole', 'Your tokenizer', 'GPT'], rows), *lines]


def plan_cost(requests: list[list[dict[str, str]]]) -> list[float | int]:
    """
    Assumes that the requests are sent one after another within 30 minutes, that a request reads the longest prefix that it shares with an earlier one from the cache, and that the rest of it is written to the cache. The few tokens that the API adds around each message are not counted.
    :return: The numbers of input, cached and written tokens of all requests, and their cost without and with caching.
    """
    totals, earlier = [0, 0, 0, 0.0, 0.0], []
    for messages in requests:
        total = sum(gpt_tokens(message['content']) for message in messages)
        cached = max((cached_tokens(messages, other) for other in earlier), default=0)
        written = total - cached
        for i, value in enumerate([total, cached, written, request_cost(total, 0, 0), request_cost(total, cached, written)]): totals[i] += value
        earlier.append(messages)
    return totals


def task3() -> tuple[dict, list[str]]:
    """
    Estimates the input cost of all questions if each request has all seven books, or only the book with the answer.
    """
    if not INSTRUCTIONS.strip(): sys.exit('Write INSTRUCTIONS first.')
    library = '\n\n'.join(BOOKS)
    plans = {
        'seven books': plan_cost([build_messages(library, question) for _, question in QUESTIONS]),
        'one book': plan_cost([build_messages(BOOKS[number - 1], question) for number, question in QUESTIONS])
    }
    checks = [request_cost(*usage) for usage in ((100_000, 0, 0), (LONG, 200_000, 72_000), (LONG + 1, 200_000, 72_000), (400_000, 0, 400_000))]
    data = {'instructions': INSTRUCTIONS, 'messages': build_messages('<<BOOKS>>', '<<QUESTION>>'), 'plans': plans, 'checks': checks}
    rows = [[name, *(f'{value:,}' for value in values[:3]), *(f'${value:.4f}' for value in values[3:])] for name, values in plans.items()]
    return data, table([f'{len(QUESTIONS)} requests', 'Input', 'Cached', 'Written', 'Cost without caching', 'Cost with caching'], rows)


def main(names: list[str]):
    """
    Runs the tasks, and saves their results in assignments/hw2/results.json and results.md.
    """
    tasks = {'task1': task1, 'task2': task2, 'task3': task3}
    if not names or any(name not in tasks for name in names): sys.exit(f'Give the name of a task: {", ".join(tasks)}.')
    path = HOMEWORK / 'results.json'
    results = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    for name in names:
        data, lines = tasks[name]()
        results[name] = {'data': data, 'lines': lines}
        print('\n'.join(['', *lines]))
    path.write_text(json.dumps(results, indent=1) + '\n', encoding='utf-8')
    sections = [line for name in tasks if name in results for line in ('', f'## Task {name[-1]}', '', *results[name]['lines'])]
    (HOMEWORK / 'results.md').write_text('\n'.join(['# Homework 2 Results', *sections]) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(sys.argv[1:])
