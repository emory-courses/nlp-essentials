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
import random
import re
import sys
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

from src.beam_search import beam_search
from src.constrained_decoding import constrain
from src.greedy_search import greedy_search
from src.ngram_models import BOOKS, read_paragraphs, unigram_count
from src.sampling import sample
from src.trigram_model import END, Pair, add_boundaries, join_pairs, trigram_estimation


# ------------------------------ Your code ------------------------------

def next_probs(text: str, logprobs: dict[str, float]) -> dict[Pair, float]:
    """
    :param text: The text so far.
    :param logprobs: The most probable next tokens of GPT-6 Luna with their log probabilities (natural logarithm).
    :return: The probabilities of the next pairs, as in a trigram model. Each pair has the text so far and a next token. The API does not return all tokens, so divide by the sum to make the probabilities add up to 1.
    """
    # TODO: Task 1
    return {}


def score(model, sequence: list[Pair]) -> float:
    """
    :param model: The trigram model or GPT-6 Luna. For both, model[pair] has the probabilities of the pairs that can come next.
    :param sequence: A text from greedy_search(), beam_search() or sample(). Its first pair is the given beginning.
    :return: The log probability (natural logarithm) of all pairs after the first one, which is the score of beam search.
    """
    # TODO: Task 1
    return 0.0


def share_usable(titles: list[str]) -> float:
    """
    :param titles: The titles that were written with one setting. Their words are separated by spaces.
    :return: The number of different titles with at most 6 words, divided by the number of all titles. A title that appears several times counts once.
    """
    # TODO: Task 2
    return 0.0


SETTING = None  # TODO: Task 2; the setting that you choose for the titles, one of the names in SETTINGS below


def allowed_pairs(probs: dict[Pair, float]) -> set[Pair]:
    """
    :param probs: The probabilities of the next pairs. The first item of each pair is the text so far, such as 'Title: The Lost', and the second item is a next token.
    :return: The pairs that may be written, so that the title gets exactly WORDS words. 'Title:' is not a word of the title. A token that completes the title (use is_complete() below) is allowed only if the title then has exactly WORDS words. Any other token is allowed if the title then has at most WORDS words. END is never allowed, because a title ends with a punctuation mark.
    """
    # TODO: Task 3
    return set()


def write_title(model, rng: random.Random) -> tuple[list[Pair], list[float]]:
    """
    :param model: GPT-6 Luna.
    :param rng: The random number generator for rng.choices(), as in sample().
    :return: The pairs of a title and a list of probabilities. The title starts with the pair ('', 'Title:'), and grows until it is complete or has LENGTH pairs. Each next pair is chosen at random from the result of constrain() with allowed_pairs(). If no pair is allowed, a period is written. The list has one number for each chosen pair: the sum of the probabilities that all allowed pairs had before constrain(), or 0 if there were none.
    """
    # TODO: Task 3
    return [('', 'Title:')], []


# ------------------------------ Provided code: do not change ------------------------------

HOMEWORK = Path(__file__).resolve().parent
MODEL = 'gpt-6-luna'
PRICES = {'input': 0.10, 'output': 0.50}  # US dollars per million tokens

# The instructions of each task, with examples of a text and its continuation
CONTINUE = 'exactly where it stops, even in the middle of a word. Write only the continuation. Begin with a space if a new word begins.'
PROMPTS = {
    'story': (f'Continue the story until the end of the sentence, {CONTINUE}', [
        ('Once upon a', ' time, a farmer lived near the woods.'), ('The rabbit jum', 'ped over the fence.'),
        ('He looked at the sky', ', which was already dark.'), ('The girl was tired, so she went ho', 'me.')]),
    'title': (f'Continue the title of a new Oz book {CONTINUE} Titles are short and end with a period.', [
        ('Title: The Lost', ' Bell of Silver Valley.'), ('Title: A Journey to the Glass Isl', 'and.'),
        ('Title:', ' Nobody Believes the Clockmaker.'), ('Title: Seven Kit', 'tens.')])
}

# Task 1
STARTS = ['So Dorothy', 'The little girl was', 'At the end of the road', 'The Lion was afraid of', 'Ozma looked at the', 'In the morning, they', 'The Scarecrow said that', 'Dorothy opened the door and']
LENGTH = 20  # the largest number of pairs in a text
BEAM = 3

# Task 2: the temperature, top-k and top-p of each setting
SETTINGS = {
    'T = 0.5': (0.5, None, 1.0), 'T = 1': (1.0, None, 1.0), 'T = 2': (2.0, None, 1.0),
    'k = 3': (1.0, 3, 1.0), 'k = 10': (1.0, 10, 1.0),
    'p = 0.5': (1.0, None, 0.5), 'p = 0.9': (1.0, None, 0.9)
}
TITLES = 40  # the number of titles for each setting

# Task 3
WORDS = 6  # the number of words that each title must have


def is_complete(text: str) -> bool:
    """
    :return: Whether a text ends with a period, question mark or exclamation mark, also inside a quotation mark.
    """
    return text.rstrip('"”’')[-1:] in ('.', '?', '!')


class GPTModel:
    """
    Makes GPT-6 Luna look like a trigram model, so that the functions of this chapter can use it. The first item of a pair is the whole text so far, not only one word, and the second item is the next token. A text ends with its first period, question mark or exclamation mark.
    """
    def __init__(self, client: OpenAI | None, task: str, saved: dict[str, dict[str, float]], common: set[str]):
        """
        :param saved: The answers that the API gave before, by text. New answers are added to it.
        :param common: Words after which a space is added if GPT-6 Luna forgot it.
        """
        self.client, self.task, self.saved, self.common, self.cost = client, task, saved, common, 0.0

    def __contains__(self, pair: Pair) -> bool:
        return pair[1] != END

    def __getitem__(self, pair: Pair) -> dict[Pair, float]:
        text = pair[0] + pair[1]
        if is_complete(text): return {(text, END): 1.0}
        if text not in self.saved: self.saved.setdefault(text, self.request(text))
        logprobs = self.saved[text]
        return next_probs(text, logprobs) if logprobs else {(text, END): 1.0}  # an empty answer is the end too

    def request(self, text: str) -> dict[str, float]:
        """
        :return: The log probabilities of the most probable next tokens, or an empty dictionary if GPT-6 Luna writes nothing.
        """
        instructions, examples = PROMPTS[self.task]
        messages = [{'role': role, 'content': content} for example in examples for role, content in zip(('user', 'assistant'), example)]
        response = self.client.responses.create(
            model=MODEL, reasoning={'effort': 'none'}, instructions=instructions, input=messages + [{'role': 'user', 'content': text}],
            include=['message.output_text.logprobs'], top_logprobs=20, max_output_tokens=16)
        self.cost += (PRICES['input'] * response.usage.input_tokens + PRICES['output'] * response.usage.output_tokens) / 1_000_000
        tokens = next(part for item in response.output if item.type == 'message' for part in item.content).logprobs
        probs = {}
        for token in tokens[0].top_logprobs if tokens else []:
            name = self.add_space(text, token.token)
            if name.strip() in ('', '.', '?', '!'): name = name.strip()  # a period after a space would count as a word
            if name: probs[name] = probs.get(name, 0) + math.exp(token.logprob)
        return {name: round(math.log(prob), 4) for name, prob in probs.items() if prob > 1e-6}

    def add_space(self, text: str, token: str) -> str:
        last = re.search(r"[^\W\d_]*$", text)[0].lower()
        return ' ' + token if token[:1].isalpha() and (text[-1] in ',;:' or last in self.common) else token


def join(sequence: list[Pair]) -> str:
    """
    :return: The text of a sequence from GPTModel, without END. Tokens have their own spaces, so join_pairs() does not fit here.
    """
    return ''.join([sequence[0][0]] + [token for _, token in sequence if token != END])


def table(header: list[str], rows: list[list]) -> list[str]:
    return ['| ' + ' | '.join(map(str, row)) + ' |' for row in (header, ['---'] + ['---:'] * (len(header) - 1), *rows)]


def parallel(function: Callable, items: list) -> list:
    """
    :return: The results of the function for all items, calculated at the same time, because most of the time is spent waiting for the API.
    """
    with ThreadPoolExecutor(32) as pool: return list(pool.map(function, items))


def task1(gpt: GPTModel) -> tuple[list, list[str]]:
    """
    Continues each beginning with greedy search and beam search, once with the trigram model and once with GPT-6 Luna.
    """
    trigrams = trigram_estimation(add_boundaries(read_paragraphs(BOOKS[:6])))
    def compare(item: tuple[str, str]) -> list:
        name, start = item
        model, first = (gpt, ('', start)) if name == 'GPT-6 Luna' else (trigrams, tuple(start.replace(',', ' ,').split()[-2:]))
        found = [greedy_search(model, first, LENGTH), beam_search(model, first, LENGTH, BEAM)[0][0]]
        write = join if model is gpt else lambda sequence: ' '.join(start.replace(',', ' ,').split()[:-2] + [join_pairs(sequence)]).removesuffix(f' {END}')
        return [name, start, *([score(model, sequence), write(sequence), [model[prev][curr] for prev, curr in zip(sequence, sequence[1:])]] for sequence in found)]
    data = parallel(compare, [(name, start) for name in ('trigram model', 'GPT-6 Luna') for start in STARTS])
    lines = table(['Beginning', 'Model', 'Greedy', 'Beam', 'Difference'], [[start, name, f'{greedy[0]:.2f}', f'{beam[0]:.2f}', f'{beam[0] - greedy[0]:.2f}'] for name, start, greedy, beam in data])
    for name, start, greedy, beam in data: lines += ['', f'{name}, greedy: {greedy[1]}', '', f'{name}, beam: {beam[1]}']
    return data, lines


def average_probability(model, sequence: list[Pair]) -> float:
    """
    :return: The geometric mean of the probabilities of all pairs after the first one, calculated with your score().
    """
    return math.exp(score(model, sequence) / (len(sequence) - 1))


def task2(gpt: GPTModel) -> tuple[dict, list[str]]:
    """
    Writes titles for a new Oz book with each setting. The same seeds are used for all settings.
    """
    keys = [(name, seed) for name in SETTINGS for seed in range(TITLES)]
    def write(key: tuple[str, int]) -> list:
        sequence = sample(gpt, ('', 'Title:'), LENGTH, random.Random(key[1]), *SETTINGS[key[0]])
        return [join(sequence).removeprefix('Title:').strip(), average_probability(gpt, sequence), score(gpt, sequence), [gpt[prev][curr] for prev, curr in zip(sequence, sequence[1:])]]
    results = parallel(write, keys)
    data, rows, lines = {'setting': SETTING, 'titles': {}, 'usable': {}}, [], []
    for i, name in enumerate(SETTINGS):
        titles = results[i * TITLES:(i + 1) * TITLES]
        data['titles'][name], data['usable'][name] = titles, share_usable([title for title, *_ in titles])
        rows.append([name + (' (chosen)' if name == SETTING else ''), f'{len({title for title, *_ in titles}) / TITLES:.0%}', f'{data["usable"][name]:.0%}', f'{sum(average for _, average, *_ in titles) / TITLES:.2f}'])
        lines += ['', f'{name}: ' + ' '.join(title for title, *_ in titles[:5])]
    return data, table(['Setting', 'Different titles', 'Usable titles', 'Average probability'], rows) + lines


def task3(gpt: GPTModel) -> tuple[dict, list[str]]:
    """
    Writes titles without and with the constraint, and finds the point of each title where the allowed tokens had the lowest probability.
    """
    free = parallel(lambda seed: join(sample(gpt, ('', 'Title:'), LENGTH, random.Random(seed))), range(TITLES))
    found = parallel(lambda seed: write_title(gpt, random.Random(seed)), range(TITLES))
    clean = lambda text: text.removeprefix('Title:').strip()
    counted = [('without constraint', [clean(title) for title in free]), ('with constraint', [clean(join(sequence)) for sequence, _ in found])]
    exact = lambda title: is_complete(title) and len(title.split()) == WORDS
    lines = table(['Titles', f'Exactly {WORDS} words', 'Different titles'], [[name, f'{sum(map(exact, titles))} of {TITLES}', len(set(titles))] for name, titles in counted])
    rows, steps = {}, {}
    for sequence, before in found:
        for prev, _ in zip(sequence, sequence[1:]):
            probs = gpt[prev]
            allowed = allowed_pairs(probs)
            steps[''.join(prev)] = [[token, prob, (text, token) in allowed] for (text, token), prob in probs.items()]
        if before:
            i = min(range(len(before)), key=before.__getitem__)
            best = max(gpt[sequence[i]].items(), key=lambda item: item[1])
            rows[clean(join(sequence))] = [before[i], f'"{best[0][1]}" ({best[1]:.0%})', f'"{sequence[i + 1][1]}"']
    ordered = sorted(rows.items(), key=lambda item: item[1][0])
    lines += [''] + table(['Title with constraint', 'Allowed before', 'Preferred token', 'Written token'], [[title, f'{prob:.1%}', best, token] for title, (prob, best, token) in ordered])
    return {'free': free, 'titles': [[[token for _, token in sequence[1:]], before] for sequence, before in found], 'steps': steps}, lines


def main(names: list[str]):
    """
    Runs the tasks, and saves their results in assignments/hw4/results.json and results.md.
    """
    tasks = {'task1': (task1, 'story'), 'task2': (task2, 'title'), 'task3': (task3, 'title')}
    if not names or any(name not in tasks for name in names): sys.exit(f'Give the name of a task: {", ".join(tasks)}.')
    if not next_probs('Once upon a', {' time': 0.0}): sys.exit('Complete next_probs() first. All tasks need it.')
    load_dotenv()
    paths = {name: HOMEWORK / name for name in ('answers.json', 'results.json')}
    answers, results = (json.loads(path.read_text(encoding='utf-8')) if path.exists() else {} for path in paths.values())
    common = {word for word, _ in unigram_count(read_paragraphs(BOOKS[:6])).most_common(100) if len(word) > 1}
    for name in names:
        function, prompt = tasks[name]
        saved = answers.setdefault(prompt, {})
        gpt, before = GPTModel(OpenAI(max_retries=5, timeout=120), prompt, saved, common), len(saved)
        try:
            data, lines = function(gpt)
        except OpenAIError as e:
            sys.exit(f'A request failed: {e}\nRun the task again to send only the missing requests.')
        finally:  # save the answers in any case, so that no request is paid twice
            if len(saved) > before:
                paths['answers.json'].write_text(json.dumps(answers, indent=0, ensure_ascii=False) + '\n', encoding='utf-8')
                print(f'{len(saved) - before} requests, cost: ${gpt.cost:.4f}')
        results[name] = {'data': data, 'lines': lines}
        print('\n'.join(['', *lines]))
    paths['results.json'].write_text(json.dumps(results, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    sections = [line for name in tasks if name in results for line in ('', f'## Task {name[-1]}', '', *results[name]['lines'])]
    (HOMEWORK / 'results.md').write_text('\n'.join(['# Homework 4 Results', *sections]) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(sys.argv[1:])
