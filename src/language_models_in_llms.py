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
import math

from dotenv import load_dotenv
from openai import OpenAI

from src.ngram_models import BOOKS, bigram_estimation, read_paragraphs, top
from src.sequence_probability import add_init


def generate(client: OpenAI, instructions: str, text: str) -> list:
    response = client.responses.create(
        model='gpt-6-luna',
        reasoning={'effort': 'none'},
        instructions=instructions,
        input=text,
        max_output_tokens=50,
        include=['message.output_text.logprobs'],
        top_logprobs=5
    )
    return response.output[0].content[0].logprobs


def loss(prob: float) -> float:
    return -math.log(prob)


def confidence(tokens: list) -> float:
    return math.exp(sum(token.logprob for token in tokens))


if __name__ == '__main__':
    load_dotenv()
    client = OpenAI()

    # Next-token Probabilities
    bigrams = bigram_estimation(add_init(read_paragraphs(BOOKS[:6])))
    print('Bigram model')
    print(f"{'his':>27}:", ', '.join(f'{word} {prob:.2f}' for word, prob in top(bigrams['his'], 4)))
    print('GPT-6 Luna')
    for text in ['his', 'raised his', 'The Tin Woodman raised his', 'The Wizard raised his']:
        first = generate(client, 'Continue the text. Write only what comes next, without repeating the text.', text)[0]
        print(f'{text:>27}:', ', '.join(f'{item.token.strip()} {math.exp(item.logprob):.2f}' for item in first.top_logprobs[:4]))

    # Training Loss
    for name, prob in [('bigram', bigrams['his']['axe']), ('GPT-6 Luna', 0.93)]:
        print(f'{name:>10}: probability {prob:.3f}, loss {loss(prob):.2f}')

    # Confidence
    questions = [
        'Who was the first president of Emory College?',
        'How many chapters does The Wonderful Wizard of Oz have?',
        'How many chapters does The Marvelous Land of Oz have?',
        'How many chapters does Dorothy and the Wizard in Oz have?',
        'How many chapters does The Road to Oz have?'
    ]
    for question in questions:
        tokens = generate(client, 'Answer with only the name or number.', question)
        print(f"{confidence(tokens):.2f}  {question} {''.join(token.token for token in tokens)}")
