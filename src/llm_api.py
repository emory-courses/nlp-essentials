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

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.responses import ParsedResponse, Response
from pydantic import BaseModel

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


def json_mode(client: OpenAI) -> Response:
    return client.responses.create(
        model=MODEL,
        input='Return the name, year and city as JSON. Emory University was founded in 1836 and is located in Atlanta.',
        text={'format': {'type': 'json_object'}}
    )


FOUNDING_SCHEMA = {
    'type': 'object',
    'properties': {
        'name': {'type': 'string'},
        'year': {'type': 'integer'},
        'city': {'type': 'string'}
    },
    'required': ['name', 'year', 'city'],
    'additionalProperties': False
}


def json_schema(client: OpenAI) -> Response:
    return client.responses.create(
        model=MODEL,
        input='Emory University was founded in 1836 and is located in Atlanta.',
        text={'format': {'type': 'json_schema', 'name': 'founding', 'schema': FOUNDING_SCHEMA, 'strict': True}}
    )


class Founding(BaseModel):
    name: str
    year: int
    city: str


def pydantic_output(client: OpenAI) -> ParsedResponse[Founding]:
    return client.responses.parse(
        model=MODEL,
        input='Emory University was founded in 1836 and is located in Atlanta.',
        text_format=Founding
    )


if __name__ == '__main__':
    # The client reads OPENAI_API_KEY from the environment
    load_dotenv()
    c = OpenAI()

    r = first_request(c)
    print(r.output_text)
    print(r.usage)

    # r = with_instructions(c)
    # print(r.output_text)
    # print(r.usage)

    # r = json_mode(c)
    # founding = json.loads(r.output_text)
    # print(founding)

    # r = json_schema(c)
    # founding = json.loads(r.output_text)
    # print(founding)
    # print(founding['year'])

    # r = pydantic_output(c)
    # print(r.output_parsed)
    # print(r.output_parsed.year)
    # print(r.output_parsed.model_dump())
