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
import json
import math
import re
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from src.ngram_models import BOOKS, read_paragraphs, unigram_count
from src.pattern_based_tokenization import tokenize_pattern
from src.sequence_probability import INIT
from src.smoothing import smoothed_unigram, unigram_smoothing

# The weights of contexts of 2 words and of 1 word in the interpolation, chosen on the sixth book
WEIGHTS = {2: 0.3, 1: 0.6}


# ------------------------------ Your code ------------------------------

def count_next(paragraphs: list[list[str]], n: int) -> dict[tuple[str, ...], Counter[str]]:
    """
    :param paragraphs: The paragraphs of the training text, each as a list of words.
    :param n: The number of words in a context, 1 or 2.
    :return: For each context of n words, how many times each word follows it. Every paragraph starts with n INIT tokens, so that its first word has a context too.
    """
    # TODO: Task 1
    return {}


def probability(model: dict, context: tuple[str, ...], word: str) -> float:
    """
    :param model: The result of build_model(): model[0] has the smoothed unigram probabilities, model[1] and model[2] the results of count_next() for contexts of 1 and 2 words.
    :param context: The 0, 1 or 2 words before the word.
    :param word: The word whose probability is estimated.
    :return: The interpolated probability. With an empty context, it is the unigram probability. Otherwise, it mixes P(word | context), with the weight WEIGHTS[len(context)], and the probability with a context that is one word shorter. If the context was never seen, only the shorter one is used.
    """
    # TODO: Task 1
    return 1.0


def perplexity(model: dict, n: int, paragraphs: list[list[str]]) -> float:
    """
    :param model: The result of build_model().
    :param n: The number of words in a context, 0, 1 or 2.
    :param paragraphs: The paragraphs of the test text, each as a list of words.
    :return: The perplexity of the model on the text, with contexts of n words.
    """
    # TODO: Task 1
    return 0.0


def predict(model: dict, context: tuple[str, str]) -> str:
    """
    :param model: The result of build_model().
    :param context: The two words before the word to predict.
    :return: The word with the highest probability(model, context, word) among all words of the training text.
    """
    # TODO: Task 2
    return ''


def confidence(logprobs: list[float]) -> float:
    """
    :param logprobs: The log probabilities (natural logarithm) of the tokens of an answer.
    :return: The probability of the whole answer, between 0 and 1.
    """
    # TODO: Task 3
    return 0.0


THRESHOLD = 0.0  # TODO: Task 3; an answer with a lower confidence is replaced by one from the book


# ------------------------------ Provided code: do not change ------------------------------

ROOT = Path(__file__).resolve().parents[2]
HOMEWORK = ROOT / 'assignments/hw3'
MODEL = 'gpt-6-luna'
PRICES = {'input': 0.10, 'cached': 0.01, 'write': 0.125, 'output': 0.50}  # US dollars per million tokens
CONTEXT = 50  # the number of words in a long context
POSITIONS = 100  # the number of words to predict in each text

# The number of the book that has the answer, the question, and what a correct answer contains (with | between two correct answers)
QUESTIONS = [
    (1, "What is the first name of Dorothy's uncle?", 'Henry'),
    (1, 'What color do the Munchkins like best?', 'blue'),
    (1, "What is the silk heart of the Tin Woodman stuffed with?", 'sawdust'),
    (1, 'What is the color of the country of the Winkies?', 'yellow'),
    (2, 'Which boy turns out to be Princess Ozma?', 'Tip|Tippetarius'),
    (2, 'Which old woman raised Tip?', 'Mombi'),
    (2, 'Who leads the Army of Revolt?', 'Jinjur'),
    (2, 'What is the name of the professor in whose schoolhouse the Woggle-Bug lived?', 'Nowitall'),
    (3, 'What was Billina the hen called before Dorothy renamed her?', 'Bill'),
    (3, 'Which princess has thirty heads?', 'Langwidere'),
    (3, 'Which company made Tiktok?', 'Tinker'),
    (3, 'What was the name of the king of Ev who sold his family to the Nome King?', 'Evoldo'),
    (4, 'What is the last name of Zeb?', 'Hugson'),
    (4, "What is the name of Zeb's horse?", 'Jim'),
    (4, 'What is the name of the Sorcerer of the Mangaboos?', 'Gwig'),
    (5, "Who is the Rainbow's daughter?", 'Polychrome'),
    (5, 'What is the short name of King Renard of Foxville?', 'Dox'),
    (5, 'What is the name of the king of Dunkiton?', 'Kik-a-bray'),
    (6, 'Which Nome general plans the invasion of the Emerald City?', 'Guph'),
    (6, 'What is the title of the ruler of the Growleywogs?', 'Gallipoot'),
    (8, "What is the name of Betsy Bobbin's mule?", 'Hank'),
    (8, 'What is the last name of Queen Ann of Oogaboo?', 'Soforth'),
    (8, 'What is the name of the dragon that Tititi-Hoochoo sends to punish Ruggedo?', 'Quox'),
    (8, 'What is the name of the Rose Princess?', 'Ozga')
]


def table(header: list[str], rows: list[list]) -> list[str]:
    return ['| ' + ' | '.join(map(str, row)) + ' |' for row in (header, ['---'] + ['---:'] * (len(header) - 1), *rows)]


def build_model(paragraphs: list[list[str]]) -> dict:
    return {0: unigram_smoothing(paragraphs), 1: count_next(paragraphs, 1), 2: count_next(paragraphs, 2)}


def task1() -> tuple[dict, list[str]]:
    """
    Trains the model on one to six books, and measures its perplexity on two other texts with contexts of 0, 1 and 2 words.
    """
    texts = {'Tik-Tok of Oz': read_paragraphs(BOOKS[6:]), 'emory-wiki.txt': read_paragraphs([ROOT / 'dat/emory-wiki.txt'])}
    data = {name: {} for name in texts}
    for books in range(1, 7):
        print(f'Training on {books} of 6 books')
        paragraphs = read_paragraphs(BOOKS[:books])
        model = build_model(paragraphs)
        for name, text in texts.items():
            words = [word for paragraph in text for word in paragraph]
            unknown = sum(word not in model[0] for word in words) / len(words)
            data[name][books] = [unigram_count(paragraphs).total(), unknown, *(perplexity(model, n, text) for n in (0, 1, 2))]
    lines = []
    for name, sizes in data.items():
        rows = [[books, f'{total:,}', f'{unknown:.1%}', *(f'{value:,.0f}' for value in values)] for books, (total, unknown, *values) in sizes.items()]
        lines += [f'Perplexity on {name}:', '', *table(['Books', 'Training words', 'Unknown words', 'No context', '1 word', '2 words'], rows), '']
    return data, lines[:-1]


def send(client: OpenAI, instructions: str, text: str) -> dict:
    """
    :param instructions: The developer message. A book is a part of it, so that it can be read from the cache.
    :param text: The user message.
    :return: The answer of the model, the log probabilities of its tokens, and the numbers of tokens.
    """
    response = client.responses.create(
        model=MODEL,
        reasoning={'effort': 'none'},
        input=[{'role': 'developer', 'content': instructions}, {'role': 'user', 'content': text}],
        max_output_tokens=30,
        include=['message.output_text.logprobs']
    )
    tokens = [token for item in response.output if item.type == 'message' for part in item.content for token in part.logprobs]
    u = response.usage
    usage = {'input': u.input_tokens, 'cached': u.input_tokens_details.cached_tokens, 'write': u.input_tokens_details.cache_write_tokens, 'output': u.output_tokens}
    return {'answer': response.output_text.strip(), 'logprobs': [token.logprob for token in tokens], 'usage': usage}


def cost(usage: dict[str, int]) -> float:
    other = usage['input'] - usage['cached'] - usage['write']
    return (PRICES['input'] * other + sum(PRICES[key] * usage[key] for key in ('cached', 'write', 'output'))) / 1_000_000


def task2(client: OpenAI) -> tuple[dict, list[str]]:
    """
    Predicts the next word at the same positions with your model, and with GPT-6 Luna for a short and a long context.
    """
    model = build_model(read_paragraphs(BOOKS[:6]))
    novel = [paragraph for paragraph in read_paragraphs(BOOKS[6:]) if len(paragraph) >= 100][5:9]
    texts = {'Tik-Tok of Oz': [word for paragraph in novel for word in paragraph], 'clockmaker.txt': [word for paragraph in read_paragraphs([ROOT / 'dat/clockmaker.txt']) for word in paragraph]}
    instructions = 'Continue the text of the user. Write only the next word or punctuation mark.'

    def ask(context: list[str]) -> dict:
        result = send(client, instructions, ' '.join(context))
        return result | {'word': (tokenize_pattern(result['answer']) or [''])[0]}

    def own(context: tuple[str, str]) -> dict:  # your prediction, its probability in your model, and the highest probability of any word
        word = predict(model, context)
        return {'yours': word, 'probability': probability(model, context, word), 'highest': max(probability(model, context, other) for other in model[0])}

    data, rows, lines, total = {}, [], [], 0.0
    for name, words in texts.items():
        positions = range(CONTEXT, CONTEXT + POSITIONS)
        with ThreadPoolExecutor(16) as pool:
            short = list(pool.map(lambda i: ask(words[i - 2:i]), positions))
            long = list(pool.map(lambda i: ask(words[i - CONTEXT:i]), positions))
        total += sum(cost(result['usage']) for result in short + long)
        data[name] = [{'context': words[i - 2:i], 'word': words[i], **own((words[i - 2], words[i - 1])), 'gpt2': a['word'], 'gpt50': b['word']} for i, a, b in zip(positions, short, long)]
        rows.append([name, *(f'{sum(item[key] == item["word"] for item in data[name]) / POSITIONS:.0%}' for key in ('yours', 'gpt2', 'gpt50'))])
        for title, right, wrong in (('only your model', 'yours', 'gpt50'), ('only GPT with 50 words', 'gpt50', 'yours')):
            found = [f'{" ".join(item["context"])} [{item["word"]}]' for item in data[name] if item[right] == item['word'] != item[wrong]]
            lines += ['', f'{name}, right with {title}: ' + (', '.join(found[:12]) or 'none')]
    print(f'Cost of this run: ${total:.4f}')
    return data, [*table(['Correct next words', 'Your model, 2 words', 'GPT, 2 words', f'GPT, {CONTEXT} words'], rows), *lines]


def is_correct(answer: str, gold: str) -> bool:
    return re.search(rf'\b(?:{gold})\b', answer, re.IGNORECASE) is not None


def answer_questions(client: OpenAI) -> list[dict]:
    """
    Answers every question twice, without the book and with it. The questions about one book are sent one after another, so that the book is read from the cache after the first one.
    """
    closed = 'Answer the question about the Oz books by L. Frank Baum. Write only the name or word that is asked for.'
    opened = 'Answer the question from the text of the book. Write only the name or word that is asked for.'

    def one_book(number: int) -> list[dict]:
        text = BOOKS[min(number, 7) - 1].read_text(encoding='utf-8')
        return [{'book': number, 'question': question, 'gold': gold, 'without': send(client, closed, question), 'with': send(client, f'{opened}\n\n<book>\n{text}\n</book>', question)} for n, question, gold in QUESTIONS if n == number]

    with ThreadPoolExecutor(7) as pool: groups = list(pool.map(one_book, sorted({n for n, _, _ in QUESTIONS})))
    return [item for group in groups for item in group]


def book_cost(items: list[dict]) -> float:
    """
    :return: The cost of sending these questions with their books, if the first request of each book writes it to the cache and the others read it.
    """
    total, seen = 0.0, set()
    for item in items:
        usage = item['with']['usage']
        prefix = usage['input'] - 50  # the question and the tokens around it are not cached
        total += cost({'input': usage['input'], 'cached': prefix if item['book'] in seen else 0, 'write': 0 if item['book'] in seen else prefix, 'output': usage['output']})
        seen.add(item['book'])
    return total


def task3(client: OpenAI) -> tuple[dict, list[str]]:
    """
    Compares three plans: no books, the book for every question, and the book only for the answers below THRESHOLD. The answers of the model are saved, so that you can change THRESHOLD without paying again.
    """
    path = HOMEWORK / 'answers.json'
    if not path.exists():
        items = answer_questions(client)
        path.write_text(json.dumps(items, indent=1) + '\n', encoding='utf-8')
        print(f'Cost of this run: ${sum(cost(item[key]["usage"]) for item in items for key in ("without", "with")):.4f}')
    items = json.loads(path.read_text(encoding='utf-8'))
    scores = [confidence(item['without']['logprobs']) for item in items]
    unsure = [item for item, score in zip(items, scores) if score < THRESHOLD]
    first = sum(cost(item['without']['usage']) for item in items)
    right = {key: [is_correct(item[key]['answer'], item['gold']) for item in items] for key in ('without', 'with')}
    mixed = [b if score < THRESHOLD else a for a, b, score in zip(right['without'], right['with'], scores)]
    plans = [['no book', sum(right['without']), 0, first], ['every question', sum(right['with']), len(items), book_cost(items)], [f'confidence below {THRESHOLD}', sum(mixed), len(unsure), first + book_cost(unsure)]]
    order = sorted(range(len(items)), key=lambda i: -scores[i])
    answers = [[items[i]['question'], items[i]['without']['answer'], f'{scores[i]:.3f}', 'yes' if right['without'][i] else 'no', items[i]['with']['answer']] for i in order]
    data = {'threshold': THRESHOLD, 'confidence': scores, 'plans': plans}
    return data, [*table(['Book sent for', f'Correct (of {len(items)})', 'Requests with a book', 'Cost'], [[*plan[:3], f'${plan[3]:.4f}'] for plan in plans]), '', *table(['Question', 'Answer without the book', 'Confidence', 'Correct', 'Answer with the book'], answers)]


def main(names: list[str]):
    """
    Runs the tasks, and saves their results in assignments/hw3/results.json and results.md.
    """
    tasks = {'task1': task1, 'task2': task2, 'task3': task3}
    if not names or any(name not in tasks for name in names): sys.exit(f'Give the name of a task: {", ".join(tasks)}.')
    load_dotenv()
    path = HOMEWORK / 'results.json'
    results = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    for name in names:
        data, lines = tasks[name]() if name == 'task1' else tasks[name](OpenAI(max_retries=5, timeout=120))
        results[name] = {'data': data, 'lines': lines}
        print('\n'.join(['', *lines]))
    path.write_text(json.dumps(results, indent=1) + '\n', encoding='utf-8')
    sections = [line for name in tasks if name in results for line in ('', f'## Task {name[-1]}', '', *results[name]['lines'])]
    (HOMEWORK / 'results.md').write_text('\n'.join(['# Homework 3 Results', *sections]) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(sys.argv[1:])
