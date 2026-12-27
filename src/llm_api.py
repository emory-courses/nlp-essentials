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


def first_request(client: OpenAI) -> Response:
    return client.responses.create(
        model=MODEL,
        input='Say hello.'
    )


def with_instructions(client: OpenAI) -> Response:
    return client.responses.create(
        model=MODEL,
        instructions='You are a pirate.',
        input='Say hello.'
    )


if __name__ == '__main__':
    # The client reads OPENAI_API_KEY from the environment
    load_dotenv()
    c = OpenAI()

    r = first_request(c)
    print(r.output_text)
    print(r.usage)

    # r = with_instructions(c)
    # print('answer:', r.output_text)
    # print(' input:', r.usage.input_tokens, 'tokens')
    # print('output:', r.usage.output_tokens, 'tokens')
