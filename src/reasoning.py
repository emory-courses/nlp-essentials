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


def default_effort(client: OpenAI) -> Response:
    return client.responses.create(
        model=MODEL,
        instructions='You are a calculator. Reply with a number only.',
        input='What is (17 * 24 - 9) / 13?'
    )


def without_reasoning(client: OpenAI) -> Response:
    return client.responses.create(
        model=MODEL,
        instructions='You are a calculator. Reply with a number only.',
        input='What is (17 * 24 - 9) / 13?',
        reasoning={'effort': 'none'}
    )


def token_limit(client: OpenAI) -> Response:
    return client.responses.create(
        model=MODEL,
        instructions='You are a calculator. Reply with a number only.',
        input='What is (17 * 24 - 9) / 13?',
        reasoning={'effort': 'high'},
        max_output_tokens=16
    )


def with_summary(client: OpenAI) -> Response:
    return client.responses.create(
        model=MODEL,
        instructions='You are a calculator. Reply with a number only.',
        input='What is (17 * 24 - 9) / 13?',
        reasoning={'effort': 'low', 'summary': 'auto'}
    )


if __name__ == '__main__':
    # The client reads OPENAI_API_KEY from the environment
    load_dotenv()
    c = OpenAI()

    r = default_effort(c)
    print('   answer:', r.output_text)
    print('   output:', r.usage.output_tokens, 'tokens')
    print('reasoning:', r.usage.output_tokens_details.reasoning_tokens, 'tokens')

    # r = without_reasoning(c)
    # print('   answer:', r.output_text)
    # print('   output:', r.usage.output_tokens, 'tokens')
    # print('reasoning:', r.usage.output_tokens_details.reasoning_tokens, 'tokens')

    # r = token_limit(c)
    # print('   status:', r.status)
    # print('   reason:', r.incomplete_details.reason)
    # print('   answer:', repr(r.output_text))
    # print('   output:', r.usage.output_tokens, 'tokens')
    # print('reasoning:', r.usage.output_tokens_details.reasoning_tokens, 'tokens')

    # r = with_summary(c)
    # summary = [part.text
    #            for item in r.output if item.type == 'reasoning'
    #            for part in item.summary]
    # print('\n'.join(summary))
    # print()
    # print('   answer:', r.output_text)
    # print('   output:', r.usage.output_tokens, 'tokens')
    # print('reasoning:', r.usage.output_tokens_details.reasoning_tokens, 'tokens')
