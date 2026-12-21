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

MODEL = 'gpt-6-luna'
STORY = 'dat/chronicles_of_narnia.txt'


def pirate_conversation(client: OpenAI) -> Response:
    # The model keeps no memory, so every earlier turn is sent again
    return client.responses.create(
        model=MODEL,
        input=[
            {'role': 'developer', 'content': 'You are a pirate.'},
            {'role': 'user', 'content': 'Say hello.'},
            {'role': 'assistant', 'content': 'Ahoy!'},
            {'role': 'user', 'content': 'Now say goodbye.'}
        ]
    )


def developer_message(path: str = STORY, length: int = 6000) -> dict:
    # A long, stable message first, so that its tokens can be cached
    with open(path) as fin:
        story = fin.read()[:length].rsplit('\n', 1)[0]

    content = 'You are a reading assistant. Answer questions using only the story below, in one sentence.\n\n' + story
    return {'role': 'developer', 'content': content}


def reply(client: OpenAI, history: list[dict], message: str) -> Response:
    history.append({'role': 'user', 'content': message})
    response = client.responses.create(
        model=MODEL,
        input=history,
        reasoning={'effort': 'none'},
        max_output_tokens=300
    )
    history.append({'role': 'assistant', 'content': response.output_text})
    return response


if __name__ == '__main__':
    # The client reads OPENAI_API_KEY from the environment
    load_dotenv()
    c = OpenAI()

    # r = pirate_conversation(c)
    # print(r.output_text)
    # print(r.usage)

    h = [developer_message()]
    while True:
        m = input('You: ')
        if not m:
            break
        r = reply(c, h, m)
        print(f'Bot: {r.output_text}')
        print(r.usage)
