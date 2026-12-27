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

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.responses import Response


def pirate_conversation(client: OpenAI) -> Response:
    # The model keeps no memory, so every earlier turn is sent again
    return client.responses.create(
        model='gpt-6-luna',
        reasoning={'effort': 'none'},
        input=[
            {'role': 'developer', 'content': 'You are a pirate.'},
            {'role': 'user', 'content': 'Say hello.'},
            {'role': 'assistant', 'content': 'Ahoy there!'},
            {'role': 'user', 'content': 'Now say goodbye.'},
            {'role': 'assistant', 'content': 'Fair winds and goodbye, matey!'},
            {'role': 'user', 'content': 'Now say thank you.'}
        ]
    )


def developer_message(path: str = 'dat/pirate_captain.txt') -> dict:
    with open(path) as fin:
        return {'role': 'developer', 'content': fin.read()}


def reply(client: OpenAI, history: list[dict], message: str) -> Response:
    history.append({'role': 'user', 'content': message})
    response = client.responses.create(
        model='gpt-6-luna',
        input=history,
        reasoning={'effort': 'none'},
        max_output_tokens=300
    )
    history.append({'role': 'assistant', 'content': response.output_text})
    return response


def stored_conversation(client: OpenAI) -> list[Response]:
    # The API stores each exchange, so every request sends only the new message and the previous id
    first = client.responses.create(model='gpt-6-luna', reasoning={'effort': 'none'}, input=[{'role': 'developer', 'content': 'You are a pirate.'}, {'role': 'user', 'content': 'Say hello.'}])
    second = client.responses.create(model='gpt-6-luna', reasoning={'effort': 'none'}, input='Now say goodbye.', previous_response_id=first.id)
    third = client.responses.create(model='gpt-6-luna', reasoning={'effort': 'none'}, input='Now say thank you.', previous_response_id=second.id)
    return [first, second, third]


if __name__ == '__main__':
    # The client reads OPENAI_API_KEY from the environment
    load_dotenv()
    client = OpenAI()

    response = pirate_conversation(client)
    print('answer:', response.output_text)
    print(' input:', response.usage.input_tokens, 'tokens')

    history = [developer_message()]
    while True:
        message = input('You: ')
        if not message: break
        response = reply(client, history, message)
        print(f'Bot: {response.output_text}')

    for response in stored_conversation(client):
        print(response.usage.input_tokens, 'input tokens:', response.output_text)
