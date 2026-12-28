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
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

from src.decoding_strategies_in_llms import vote


# ------------------------------ Your code ------------------------------

def reshape(logprobs: dict[str, float], temperature: float, p: float) -> dict[str, float]:
    """
    :param logprobs: The most probable next tokens of GPT-6 Luna with their log probabilities (natural logarithm), in any order.
    :param temperature: The temperature, a number above 0. It is applied first.
    :param p: The total probability that top-p keeps, applied to the probabilities after the temperature.
    :return: The tokens that can still be chosen, with probabilities that add up to 1.
    """
    # TODO: Task 1
    return {}


def distance(expected: dict[str, float], written: list[str]) -> float:
    """
    :param expected: The result of reshape().
    :param written: The first tokens that GPT-6 Luna wrote in many answers to the same request.
    :return: Half of the sum of the absolute differences between the expected probability of each token and its share in the written ones. Include the tokens that are in only one of the two. The result is 0 if both are the same, and 1 if they have no token in common.
    """
    # TODO: Task 1
    return 1.0


def share_correct(answers: list[str], gold: str) -> float:
    """
    :param answers: The answers to one calculation.
    :param gold: The correct answer.
    :return: The share of the answers that are correct, between 0 and 1.
    """
    # TODO: Task 2
    return 0.0


def share_usable(titles: list[str]) -> float:
    """
    :param titles: The titles for a new book that GPT-6 Luna wrote. Each must have exactly 6 words, separated by spaces.
    :return: The number of different titles with exactly 6 words, divided by the number of all titles. A title that appears several times counts once.
    """
    # TODO: Task 2
    return 0.0


SETTINGS = {'calculations': None, 'titles': None}  # TODO: Task 2; the temperature that you choose for each, one of TEMPERATURES


def vote_accuracy(answers: list[str], gold: str, n: int) -> float:
    """
    :param answers: The answers to one calculation.
    :param gold: The correct answer.
    :param n: The number of answers in each vote. The number of all answers can be divided by it.
    :return: The share of correct votes, between 0 and 1, if the first n answers vote together, then the next n, and so on. Use vote(), which is imported above.
    """
    # TODO: Task 3
    return 0.0


# ------------------------------ Provided code: do not change ------------------------------

HOMEWORK = Path(__file__).resolve().parent
MODEL = 'gpt-6-luna'
PRICES = {'input': 0.10, 'output': 0.50}  # US dollars per million tokens
TEMPERATURES = [0, 0.5, 1, 1.5, 2]

# Task 1: the instructions and the input of three requests, and the settings to compare
PROMPTS = {
    'author': ('Reply with the name only.', 'Who wrote The Wonderful Wizard of Oz?'),
    'story': ('Continue the text. Write only what comes next, without repeating the text.', 'The Tin Woodman raised his'),
    'character': ('Write only one first name.', 'Suggest a name for a new character in an Oz book.')
}
STRATEGIES = [(0.5, 1), (1.5, 1), (1, 0.5)]
WRITTEN = 50  # the number of answers for each request and setting

# Task 2
CALCULATIONS = ['(17 * 24 - 9) / 13', '(23 * 31 - 5) / 17', '(38 * 27 - 14) / 19', '(47 * 22 + 9) / 16', '(33 * 41 + 6) / 26', '(71 * 14 - 8) / 31', '(64 * 13 + 5) / 27', '(46 * 19 + 8) / 21']
DIRECT = 'Reply with the number only.'
TITLE = ('Reply with the title only.', 'Invent a title for a new Oz book. It must have exactly 6 words.')
TITLES = 40  # the number of titles for each temperature

# Task 3
HARD_CALCULATIONS = CALCULATIONS[:3] + ['(6389 * 748 + 91) / 57', '(4817 * 293 - 66) / 47', '(5273 * 6418 + 9) / 83']
STEPS = 'Calculate step by step in at most 5 short lines. Write only the final number on the last line.'
ANSWERS = 45  # the number of answers to each calculation
VOTES = [1, 5, 15]


def table(header: list[str], rows: list[list]) -> list[str]:
    return ['| ' + ' | '.join(map(str, row)) + ' |' for row in (header, ['---'] + ['---:'] * (len(header) - 1), *rows)]


def send(client: OpenAI, instructions: str, text: str, logprobs: bool = False, **settings) -> dict:
    """
    :return: The answer, its cost, and with logprobs, the first token and the log probabilities of the most probable first tokens.
    """
    if logprobs: settings |= {'include': ['message.output_text.logprobs'], 'top_logprobs': 20, 'max_output_tokens': 16}
    response = client.responses.create(model=MODEL, reasoning={'effort': 'none'}, instructions=instructions, input=text, **settings)
    usage = response.usage
    result = {'answer': response.output_text.strip(), 'cost': (PRICES['input'] * usage.input_tokens + PRICES['output'] * usage.output_tokens) / 1_000_000}
    if logprobs:
        first = next(part for item in response.output if item.type == 'message' for part in item.content).logprobs[0]
        result |= {'first': first.token, 'top': {token.token: token.logprob for token in first.top_logprobs}}
    return result


def send_all(client: OpenAI, name: str, requests: list[dict]) -> list[dict]:
    """
    Sends the requests of a task, and saves the answers, so that you can run the task again without paying. If some requests fail, the next run sends only those.
    """
    path = HOMEWORK / 'answers.json'
    saved = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    results = saved.setdefault(name, [None] * len(requests))
    missing = [i for i, result in enumerate(results) if result is None]
    if not missing: return results

    def try_send(i: int) -> dict | None:
        try:
            return send(client, **requests[i])
        except OpenAIError as e:
            print(f'A request failed: {e}')

    print(f'Sending {len(missing)} requests')
    with ThreadPoolExecutor(8) as pool:
        for i, result in zip(missing, pool.map(try_send, missing)): results[i] = result
    path.write_text(json.dumps(saved, indent=1) + '\n', encoding='utf-8')
    print(f'Cost of this run: ${sum(results[i]["cost"] for i in missing if results[i]):.4f}')
    if None in results: sys.exit(f'{results.count(None)} requests failed. Run the task again to send only those.')
    return results


def number(answer: str) -> str:
    """
    :return: The last word of an answer as a number with 2 decimals, or the word itself if it is not a number.
    """
    word = (answer.split() or [''])[-1].replace(',', '').strip('*$.')
    try: return f'{float(word):.2f}'
    except ValueError: return word


def solve(calculation: str) -> str:
    return f'{eval(calculation):.2f}'


def question(calculation: str) -> str:
    return f'What is {calculation}? Round to 2 decimals.'


def average(probabilities: list[dict[str, float]]) -> dict[str, float]:
    """
    :return: The log probabilities of the average probability of each token, because equal requests can get slightly different ones.
    """
    tokens = {token for logprobs in probabilities for token in logprobs}
    return {token: math.log(sum(math.exp(logprobs[token]) for logprobs in probabilities if token in logprobs) / len(probabilities)) for token in sorted(tokens)}


def task1(client: OpenAI) -> tuple[dict, list[str]]:
    """
    Predicts from the log probabilities which first tokens GPT-6 Luna writes with other settings, and compares this with what it does write.
    """
    keys = [(name, strategy) for name in PROMPTS for strategy in [None, *STRATEGIES] for _ in range(WRITTEN if strategy else 5)]
    requests = [{'instructions': PROMPTS[name][0], 'text': PROMPTS[name][1], 'logprobs': True} | ({'temperature': strategy[0], 'top_p': strategy[1]} if strategy else {}) for name, strategy in keys]
    results = list(zip(keys, send_all(client, 'task1', requests)))
    data, rows = [], []
    for name in PROMPTS:
        logprobs = average([result['top'] for key, result in results if key == (name, None)])
        original = reshape(logprobs, 1, 1)
        for temperature, p in STRATEGIES:
            written = [result['first'] for key, result in results if key == (name, (temperature, p))]
            expected = reshape(logprobs, temperature, p)
            best = max(logprobs, key=logprobs.get)
            data.append({'prompt': name, 'temperature': temperature, 'p': p, 'logprobs': logprobs, 'written': written, 'expected': expected, 'distance': distance(expected, written)})
            rows.append([name, temperature, p, len(expected), best, *(f'{value:.0%}' for value in (original.get(best, 0), expected.get(best, 0), written.count(best) / len(written))), f'{data[-1]["distance"]:.2f}'])
    return data, table(['Request', 'Temperature', 'Top-p', 'Tokens kept', 'Best token', 'Original', 'Expected', 'Written', 'Distance'], rows)


def task2(client: OpenAI) -> tuple[dict, list[str]]:
    """
    Measures the answers to calculations and the titles for a new book at five temperatures.
    """
    keys = [(calculation, temperature) for calculation in CALCULATIONS for temperature in TEMPERATURES for _ in range(10)]
    requests = [{'instructions': DIRECT, 'text': question(calculation), 'temperature': temperature} for calculation, temperature in keys]
    keys += [('title', temperature) for temperature in TEMPERATURES for _ in range(TITLES)]
    requests += [{'instructions': TITLE[0], 'text': TITLE[1], 'temperature': temperature} for name, temperature in keys if name == 'title']
    results = list(zip(keys, send_all(client, 'task2', requests)))
    get = lambda name, temperature: [result['answer'] for key, result in results if key == (name, temperature)]
    correct = {t: sum(share_correct([number(answer) for answer in get(calculation, t)], solve(calculation)) for calculation in CALCULATIONS) / len(CALCULATIONS) for t in TEMPERATURES}
    usable = {t: share_usable(get('title', t)) for t in TEMPERATURES}
    mark = lambda name, t: ' (chosen)' if SETTINGS[name] == t else ''
    rows = [[t, f'{correct[t]:.0%}{mark("calculations", t)}', f'{usable[t]:.0%}{mark("titles", t)}'] for t in TEMPERATURES]
    lines = table(['Temperature', 'Correct calculations', 'Usable titles'], rows)
    for t in TEMPERATURES: lines += ['', f'Titles at temperature {t}: ' + '; '.join(get('title', t)[:5])]
    return {'settings': SETTINGS, 'correct': list(correct.values()), 'usable': list(usable.values())}, lines


def task3(client: OpenAI) -> tuple[dict, list[str]]:
    """
    Compares votes over 1, 5 and 15 answers to each calculation, for answers with and without steps.
    """
    ways = {'number only': DIRECT, 'with steps': STEPS}
    keys = [(way, calculation) for way in ways for calculation in HARD_CALCULATIONS for _ in range(ANSWERS)]
    results = list(zip(keys, send_all(client, 'task3', [{'instructions': ways[way], 'text': question(calculation), 'temperature': 1} for way, calculation in keys])))
    data, rows = [], []
    for way in ways:
        for calculation in HARD_CALCULATIONS:
            answers, gold = [number(result['answer']) for key, result in results if key == (way, calculation)], solve(calculation)
            accuracies = [vote_accuracy(answers, gold, n) for n in VOTES]
            common, share = vote(answers)
            data.append([way, calculation, *accuracies])
            rows.append([calculation, way, gold, f'{common} ({share:.0%})', *(f'{accuracy:.0%}' for accuracy in accuracies)])
    return data, table(['Calculation', 'Answers', 'Correct', 'Most common', *(f'Vote over {n}' for n in VOTES)], rows)


def main(names: list[str]):
    """
    Runs the tasks, and saves their results in assignments/hw4/results.json and results.md.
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
    (HOMEWORK / 'results.md').write_text('\n'.join(['# Homework 4 Results', *sections]) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(sys.argv[1:])
