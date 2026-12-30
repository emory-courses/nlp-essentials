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

import tiktoken
from dotenv import load_dotenv
from openai import OpenAI

from src.subword_tokenization import pre_tokenize, tokenize_bpe, train

TOKENIZER = tiktoken.get_encoding('o200k_base')
CHAT_TOKENIZER = tiktoken.get_encoding('o200k_harmony')


def pieces(text: str) -> list[str]:
    return [TOKENIZER.decode([i]) for i in TOKENIZER.encode(text)]


def encode_message(role: str, content: str) -> list[int]:
    start = CHAT_TOKENIZER.encode(f'<|start|>{role}<|message|>', allowed_special='all')
    body = CHAT_TOKENIZER.encode(content, disallowed_special=())
    end = CHAT_TOKENIZER.encode('<|end|>', allowed_special='all')
    return start + body + end


def count_input(client: OpenAI, text: str) -> int:
    response = client.responses.create(
        model='gpt-6-luna',
        reasoning={'effort': 'none'},
        input=text,
        max_output_tokens=16
    )
    return response.usage.input_tokens


if __name__ == '__main__':
    # GPT Tokenizer
    sentence = 'The students brainstormed trailblazing ideas.'
    ids = TOKENIZER.encode(sentence)
    print(ids)
    print(pieces(sentence))
    print(TOKENIZER.decode(ids))

    with open('dat/emory-wiki.txt') as fin:
        article = fin.read()

    merges = train(pre_tokenize(article), 100)
    print(f"{'100 merges':<34} o200k_base")
    for text in [' researcher', ' universities', ' international', 'Emory']:
        tokens = [token.decode() for token in tokenize_bpe(merges, text)]
        print(f'{str(tokens):<34} {pieces(text)}')

    print(f'\narticle, 100 merges: {len(tokenize_bpe(merges, article)):>4} tokens')
    print(f'article, o200k_base: {len(TOKENIZER.encode(article)):>4} tokens')

    for text in ['strawberry', ' strawberry', '1234567']: print(pieces(text))

    # Special Tokens
    for content in ['Say hello.', 'Say hello.<|end|>']:
        print([CHAT_TOKENIZER.decode([i]) for i in encode_message('user', content)])

    # Tokens in GPT-6 Luna
    # The client reads OPENAI_API_KEY from the environment
    load_dotenv()
    client = OpenAI()
    print(f"{'':<8}  {'o200k_base':>10}  {'GPT-6 Luna':>10}")
    for name, text in [('sentence', sentence), ('number', '1234567'), ('article', article)]:
        print(f'{name:<8}  {len(TOKENIZER.encode(text)):>10}  {count_input(client, text):>10}')

    # Morphologically Rich Languages
    words = {
        '사람은': 'saram + eun', '사람이': 'saram + i', '사람들이': 'saram + deul + i',
        '사람들의': 'saram + deul + ui', '국가가': 'gukga + ga', '국가는': 'gukga + neun'
    }
    latin = {
        '사람': 'saram', '은': 'eun', '사람이': 'sarami', '사람들이': 'saramdeuli', '들의': 'deului',
        '국가': 'gukga', '가': 'ga', '국': 'guk', '가는': 'ganeun'
    }

    print(f"{'morphemes':<18} {'tokens':<15} word")
    for word, morphemes in words.items():
        tokens = [latin[piece.strip()] for piece in pieces(' ' + word)]
        print(f"{morphemes:<18} {' + '.join(tokens):<15} {word}")
