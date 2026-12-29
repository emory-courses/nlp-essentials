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
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from dotenv import load_dotenv
from openai import OpenAI

from src.pattern_based_tokenization import tokenize_pattern


def ask(client: OpenAI, instructions: str, question: str, **settings) -> str:
    response = client.responses.create(
        model='gpt-6-luna',
        reasoning={'effort': 'none'},
        instructions=instructions,
        input=question,
        **settings
    )
    return response.output_text.strip()


def continue_text(client: OpenAI, start: str, length: int) -> list[str]:
    sequence = start.split()
    while len(sequence) < length:
        answer = ask(client, 'Continue the text of the user. Write only the next word or punctuation mark.', ' '.join(sequence[-2:]), temperature=0)
        if not answer: break
        sequence.append(tokenize_pattern(answer)[0])
    return sequence


def ask_many(client: OpenAI, n: int, instructions: str, question: str, **settings) -> list[str]:
    with ThreadPoolExecutor(10) as pool:
        return list(pool.map(lambda _: ask(client, instructions, question, **settings), range(n)))


def choice(options: list[str]) -> dict:
    schema = {
        'type': 'object',
        'properties': {'answer': {'type': 'string', 'enum': options}},
        'required': ['answer'],
        'additionalProperties': False
    }
    return {'format': {'type': 'json_schema', 'name': 'choice', 'schema': schema, 'strict': True}}


def vote(answers: list[str]) -> tuple[str, float]:
    answer, count = Counter(answers).most_common(1)[0]
    return answer, count / len(answers)


if __name__ == '__main__':
    load_dotenv()
    client = OpenAI()

    # Context
    for start in ['When they', 'So Dorothy']:
        print('last two words:', ' '.join(continue_text(client, start, 12)))
        print('whole text:    ', start, ask(client, 'Continue the text of the user until the end of the sentence. Write only what comes next, without repeating the text.', start, temperature=0))
        print()

    # Settings
    for temperature in [0, 0.5, 1, 2]:
        names = Counter(ask_many(client, 20, 'Reply with the name only.', 'Suggest one name for a new character in an Oz book.', temperature=temperature))
        print(f'temperature {temperature}, different names: {len(names)}')
        for name, count in names.most_common(3): print(f'{count:>4} {name}')
        print()

    for top_p in [0.1, 0.5, 0.9]:
        names = Counter(ask_many(client, 20, 'Reply with the name only.', 'Suggest one name for a new character in an Oz book.', top_p=top_p))
        print(f'top_p {top_p}, different names: {len(names)}')
        for name, count in names.most_common(3): print(f'{count:>4} {name}')
        print()

    # Constraints
    for options in [['L. Frank Baum', 'Lewis Carroll', 'Mark Twain'], ['Lewis Carroll', 'Mark Twain', 'Jules Verne']]:
        answers = ask_many(client, 20, 'Answer the question.', 'Who wrote The Wonderful Wizard of Oz?', text=choice(options))
        print('options:', ', '.join(options))
        for name, count in Counter(json.loads(answer)['answer'] for answer in answers).most_common(): print(f'{count:>4} {name}')
        print()

    # Majority Vote
    direct = 'Reply with the number only.'
    steps = 'Calculate step by step in at most 5 short lines. Write only the final number on the last line.'
    for expression in ['(33 * 41 + 6) / 26', '(4817 * 293 - 66) / 47']:
        gold = f'{eval(expression):.2f}'
        print(f'{expression} = {gold}')
        for name, instructions in [('direct', direct), ('steps', steps)]:
            answers = ask_many(client, 20, instructions, f'What is {expression}? Round to 2 decimals.', temperature=1)
            numbers = [answer.split()[-1].replace(',', '') for answer in answers]
            answer, share = vote(numbers)
            print(f'{name:>7}: {numbers.count(gold):>2} of 20 right, vote {answer} ({share:.0%})')
        print()
