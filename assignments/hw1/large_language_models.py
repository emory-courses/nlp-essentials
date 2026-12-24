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
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

LUNA, TERRA = 'gpt-6-luna', 'gpt-6.1-terra'

# US dollars per million tokens: input, cached input, cache write (30 minutes), output
PRICES = {
    LUNA: {'input': 0.10, 'cached': 0.01, 'write': 0.125, 'output': 0.50},
    TERRA: {'input': 1.00, 'cached': 0.05, 'write': 1.25, 'output': 5.00}
}


class AllRequired(BaseModel):
    """A record in which the model must fill in every field."""
    first_date: str
    last_date: str
    meetings: int
    start_time: str
    end_time: str
    location: str
    total_fee: float
    register_by: str


# ------------------------------ Your code ------------------------------

class EmptyAllowed(BaseModel):
    """A record with the same fields, in which the model can leave any field empty (None)."""
    # TODO: Task 1


VAGUE_PROMPT = 'Extract the event series information from the announcement.'
CLEAR_PROMPT = ''  # TODO: Task 2


def cost(model: str, usage: dict) -> float:
    """
    :param model: The name of the model, a key of PRICES.
    :param usage: The number of tokens: input (all input tokens, including cached and write), cached, write, and output (including reasoning).
    :return: The cost of these tokens in US dollars.
    """
    # TODO: Task 4
    return 0


@dataclass
class Setup:
    prediction: int | None  # how many of the 15 records you expect to be correct
    prompt: str
    record: type[BaseModel] = EmptyAllowed
    examples: bool = False  # add the 6 solved examples to the prompt
    effort: str = 'none'  # the reasoning effort
    model: str = LUNA
    announcement_first: bool = False  # send the announcement before the prompt


# TODO: Before you run a setup, replace its None with your prediction, a number from 0 to 15.
SETUPS = {
    # Task 1: Structured Output
    'all_required': Setup(None, VAGUE_PROMPT, AllRequired),
    'empty_allowed': Setup(None, VAGUE_PROMPT),
    # Task 2: Prompting
    'clear_prompt': Setup(None, CLEAR_PROMPT),
    'examples': Setup(None, CLEAR_PROMPT, examples=True),
    # Task 3: Reasoning
    'reasoning': Setup(None, CLEAR_PROMPT, examples=True, effort='low'),
    # Task 4: Prompt Caching
    'announcement_first': Setup(None, CLEAR_PROMPT, examples=True, effort='low', announcement_first=True),
    # Task 5: Model Choice
    'terra': Setup(None, CLEAR_PROMPT, examples=True, model=TERRA),
    'terra_reasoning': Setup(None, CLEAR_PROMPT, examples=True, effort='low', model=TERRA)
}


# ------------------------------ Provided code: do not change ------------------------------

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'dat/event_series'
HOMEWORK = ROOT / 'assignments/hw1'
FIELDS = list(AllRequired.model_fields)
TOKENS = ['input', 'cached', 'write', 'output', 'reasoning']
RUNS = 3


def read_json(path: Path) -> list | dict:
    return json.loads(path.read_text(encoding='utf-8'))


def full_prompt(setup: Setup) -> str:
    if not setup.examples: return setup.prompt
    examples = [f'<announcement>{item["text"]}</announcement>\n{json.dumps(item["record"])}' for item in read_json(DATA / 'examples.json')]
    return '\n\n'.join([setup.prompt, 'Examples:', *examples])


def output_format(record: type[BaseModel]) -> dict:
    if list(record.model_fields) != FIELDS: raise ValueError(f'{record.__name__} must have the same fields as AllRequired, in the same order')
    return {'type': 'json_schema', 'name': 'event_series', 'schema': record.model_json_schema() | {'additionalProperties': False}, 'strict': True}


def wrong_fields(record: dict | None, gold: dict) -> list[str]:
    """
    :param record: The record from the model, or None if its answer was cut off.
    :param gold: The correct record.
    """
    def same(a, b) -> bool:
        if isinstance(a, str) and isinstance(b, str): a, b = a.lower().removeprefix('the ').strip(), b.lower()
        return a == b
    return [field for field in FIELDS if record is None or not same(record.get(field), gold[field])]


def send(client: OpenAI, setup: Setup, text: str, batch: str) -> dict:
    """
    Sends one announcement. The batch id at the start of the prompt keeps a run from reading the cache of an earlier run.
    """
    prompt = {'role': 'developer', 'content': f'Batch: {batch}\n\n{full_prompt(setup)}'}
    announcement = {'role': 'user', 'content': f'<announcement>{text}</announcement>'}
    messages = [announcement, prompt] if setup.announcement_first else [prompt, announcement]
    response = client.responses.create(model=setup.model, input=messages, text={'format': output_format(setup.record)}, reasoning={'effort': setup.effort}, max_output_tokens=4000)
    try:
        record = json.loads(response.output_text)
    except json.JSONDecodeError:
        record = None
    u = response.usage
    counts = [u.input_tokens, u.input_tokens_details.cached_tokens, u.input_tokens_details.cache_write_tokens, u.output_tokens, u.output_tokens_details.reasoning_tokens]
    return {'batch': batch, 'id': response.id, 'record': record, 'usage': dict(zip(TOKENS, counts))}


def run(client: OpenAI, name: str):
    """
    Sends every announcement RUNS times, and saves the results in assignments/hw1/runs/.
    """
    setup, items = SETUPS[name], read_json(DATA / 'announcements.json')
    if setup.prediction is None: raise ValueError(f'write your prediction for "{name}" in SETUPS first')
    if not setup.prompt: raise ValueError('write CLEAR_PROMPT first')

    def one_run(_) -> list[dict]:
        # The first request writes the prompt to the cache, so it must finish before the others start.
        batch = uuid.uuid4().hex[:8]
        first = send(client, setup, items[0]['text'], batch)
        with ThreadPoolExecutor(3) as pool:
            return [first, *pool.map(lambda item: send(client, setup, item['text'], batch), items[1:])]

    with ThreadPoolExecutor(RUNS) as pool:
        runs = list(pool.map(one_run, range(RUNS)))
    data = {'setup': name, 'prediction': setup.prediction, 'model': setup.model, 'effort': setup.effort, 'announcement_first': setup.announcement_first, 'prompt': full_prompt(setup), 'format': output_format(setup.record), 'runs': runs}
    path = HOMEWORK / f'runs/{name}.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')

    # The ledger keeps the tokens of every run, including those that you repeat later.
    results = [result for results in runs for result in results]
    with open(HOMEWORK / 'ledger.jsonl', 'a', encoding='utf-8') as fout:
        fout.write(json.dumps({'setup': name, 'model': setup.model, 'requests': len(results), 'usage': total_usage(results)}) + '\n')
    show_errors(name)


def total_usage(results: list[dict]) -> dict:
    return {key: sum(result['usage'][key] for result in results) for key in TOKENS}


def find_errors(data: dict) -> dict[tuple[int, str], list]:
    """
    :return: The wrong values of a setup by announcement and field.
    """
    found = {}
    for results in data['runs']:
        for i, (result, item) in enumerate(zip(results, read_json(DATA / 'announcements.json')), 1):
            for field in wrong_fields(result['record'], item['record']): found.setdefault((i, field), []).append((result['record'] or {}).get(field))
    return dict(sorted(found.items(), key=lambda error: error[0][0]))


def show_errors(name: str):
    """
    Prints the wrong values of a setup, starting with the fields that should be empty.
    """
    items, found = read_json(DATA / 'announcements.json'), find_errors(read_json(HOMEWORK / f'runs/{name}.json'))
    print(f'\n===== {name} =====')
    for title, empty in (('Fields that should be empty', True), ('Other wrong values', False)):
        print(f'\n{title}')
        for (i, field), values in found.items():
            gold = items[i - 1]['record'][field]
            if (gold is None) == empty: print(f'  Announcement {i:>2}, {field}: {" / ".join(map(repr, values))}' + ('' if empty else f' instead of {gold!r}'))


def show_tables():
    """
    Prints the results of all saved setups and the total cost of each model, and saves them in assignments/hw1/results.md.
    """
    lines = ['| Setup | Predicted | Correct records (of 15) | Correct fields | Should be empty | Input | Cached | Output | Reasoning | Cost |', '|---|---:|:---:|---:|---:|---:|---:|---:|---:|---:|']
    items = read_json(DATA / 'announcements.json')
    for name in SETUPS:
        path = HOMEWORK / f'runs/{name}.json'
        if not path.exists(): continue
        data = read_json(path)
        results, found = [result for results in data['runs'] for result in results], find_errors(data)
        correct = ', '.join(str(sum(not wrong_fields(result['record'], item['record']) for result, item in zip(results, items))) for results in data['runs'])
        fields = 1 - sum(map(len, found.values())) / (len(results) * len(FIELDS))
        filled = sum(len(values) for (i, field), values in found.items() if items[i - 1]['record'][field] is None)
        usage = total_usage(results)
        tokens = ' | '.join(f'{usage[key] / len(results):.0f}' for key in ('input', 'cached', 'output', 'reasoning'))
        lines.append(f'| {name} | {data["prediction"]} | {correct} | {fields:.0%} | {filled} | {tokens} | ${cost(data["model"], usage):.4f} |')

    ledger = HOMEWORK / 'ledger.jsonl'
    entries = [json.loads(line) for line in ledger.read_text(encoding='utf-8').splitlines()] if ledger.exists() else []
    if not entries: return
    lines += ['', '| Model | Requests | Total cost |', '|---|---:|---:|']
    for model in PRICES:
        rows = [entry for entry in entries if entry['model'] == model]
        if rows: lines.append(f'| {model} | {sum(row["requests"] for row in rows)} | ${cost(model, total_usage(rows)):.4f} |')
    (HOMEWORK / 'results.md').write_text('\n'.join(['# Homework 1 Results', '', *lines]) + '\n', encoding='utf-8')
    print('\n' + '\n'.join(lines))


if __name__ == '__main__':
    names = sys.argv[1:]
    unknown = [name for name in names if name not in SETUPS]
    if unknown: sys.exit(f'Unknown setup: {", ".join(unknown)}. Choose from {", ".join(SETUPS)}.')
    if names:
        load_dotenv()
        client = OpenAI(max_retries=5, timeout=120)
        for name in names: run(client, name)
    show_tables()
