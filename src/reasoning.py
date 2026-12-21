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


def without_reasoning(client: OpenAI) -> Response:
    return client.responses.create(
        model=MODEL,
        instructions='You are a calculator. Reply with a number only.',
        input='What is (17 * 24 - 9) / 13?',
        reasoning={'effort': 'none'}
    )


def with_summary(client: OpenAI) -> Response:
    return client.responses.create(
        model=MODEL,
        instructions='You are a calculator. Reply with a number only.',
        input='What is (17 * 24 - 9) / 13?',
        reasoning={'effort': 'low', 'summary': 'auto'}
    )


def with_parameters(client: OpenAI) -> Response:
    return client.responses.create(
        model=MODEL,
        instructions='You are a calculator. Reply with a number only.',
        input='What is (17 * 24 - 9) / 13?',
        reasoning={'effort': 'high'},
        max_output_tokens=16
    )


if __name__ == '__main__':
    # The client reads OPENAI_API_KEY from the environment
    load_dotenv()
    c = OpenAI()

    r = without_reasoning(c)
    print(r.output_text)
    print(r.usage)

    # r = with_summary(c)
    # for item in r.output:
    #     if item.type == 'reasoning':
    #         for part in item.summary:
    #             print(part.text)
    # print(r.output_text)
    # print(r.usage)

    # r = with_parameters(c)
    # print(r.status)
    # print(r.incomplete_details)
    # print(repr(r.output_text))
    # print(r.usage)
