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

import hashlib
import json
import os

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

# The model used throughout the course; change it here only
MODEL = 'gpt-6-luna'
CACHE_PATH = 'dat/llm_cache.json'


def _read_cache(path: str) -> dict:
    if not os.path.exists(path):
        return dict()
    with open(path) as fin:
        return json.load(fin)


def generate(prompt: str, instructions: str = '', schema: type[BaseModel] | None = None,
             effort: str = 'none', max_output_tokens: int = 1000) -> str | BaseModel:
    """
    Sends a request to the model, or returns the saved response to an identical earlier request.

    :param prompt: the input text.
    :param instructions: how the model should behave.
    :param schema: the form of the answer for structured output.
    :param effort: how much the model reasons before answering.
    :param max_output_tokens: the most tokens the model may generate.
    :return: an object of the schema if given; otherwise, the output text.
    """
    request = dict(model=MODEL, input=prompt, instructions=instructions,
                   reasoning={'effort': effort}, max_output_tokens=max_output_tokens)
    signature = dict(request, schema=schema.model_json_schema() if schema else None)
    key = hashlib.sha256(json.dumps(signature, sort_keys=True).encode()).hexdigest()
    cache = _read_cache(CACHE_PATH)

    if key not in cache:
        load_dotenv()
        client = OpenAI()
        if schema:
            response = client.responses.parse(text_format=schema, **request)
        else:
            response = client.responses.create(**request)

        # Incomplete or refused responses are not saved
        if response.status != 'completed' or not response.output_text:
            raise RuntimeError(f'No answer from the model (status: {response.status})')

        cache[key] = dict(output=response.output_text,
                          input_tokens=response.usage.input_tokens,
                          output_tokens=response.usage.output_tokens)
        os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
        with open(CACHE_PATH, 'w') as fout:
            json.dump(cache, fout, indent=2)

    output = cache[key]['output']
    return schema.model_validate_json(output) if schema else output
