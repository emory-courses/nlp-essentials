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


def read(path: str) -> str:
    with open(path) as fin:
        return fin.read()


def ask(client: OpenAI, instructions: str, question: str) -> Response:
    # The same long instructions start every request, so their tokens can be cached
    return client.responses.create(
        model='gpt-6-luna',
        instructions=instructions,
        input=question,
        reasoning={'effort': 'none'},
        max_output_tokens=300
    )


if __name__ == '__main__':
    # The client reads OPENAI_API_KEY from the environment
    load_dotenv()
    client = OpenAI()

    persona = read('dat/pirate_captain.txt')
    questions = ['Who is your first mate?', 'What does the cook put in the stew?', 'Where is the ship going?']

    print(f"{'input':>6}  {'cached':>6}  {'write':>6}")
    for question in questions:
        usage = ask(client, persona, question).usage
        print(f'{usage.input_tokens:>6}  {usage.input_tokens_details.cached_tokens:>6}  {usage.input_tokens_details.cache_write_tokens:>6}')

    # A 12-hour lifetime; the changed start makes a new prefix to write
    response = client.responses.create(
        model='gpt-6-luna',
        instructions='Captain Redbeard, 12-hour edition.\n\n' + persona,
        input='Say hello.',
        reasoning={'effort': 'none'},
        max_output_tokens=300,
        prompt_cache_options={'ttl': '12h'}
    )
    written = response.usage.input_tokens_details.cache_write_tokens_details
    print('  12 hours:', written.ttl_12h_tokens, 'tokens')
    print('30 minutes:', written.ttl_30m_tokens, 'tokens')
