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

TOKENIZER = tiktoken.get_encoding('o200k_base')
GPT2 = tiktoken.get_encoding('gpt2')


def pieces(text: str) -> list[str]:
    return [TOKENIZER.decode([i]) for i in TOKENIZER.encode(text)]


def count_tokens(language: str) -> tuple[int, int, int]:
    with open(f'dat/udhr/{language}.txt') as fin:
        text = fin.read()
    return len(text), len(GPT2.encode(text)), len(TOKENIZER.encode(text))


if __name__ == '__main__':
    # GPT Tokenizer
    sentence = 'The students brainstormed trailblazing ideas.'
    print(TOKENIZER.encode(sentence))
    print(pieces(sentence))

    # Words and Numbers
    for text in ['strawberry', ' strawberry', 'unhappiness', ' unhappiness', '1234567']: print(pieces(text))

    # Token Counts
    samples = {}
    for name, path in [('story', 'dat/chronicles_of_narnia.txt'), ('article', 'dat/emory-wiki.txt'), ('code', 'src/llm_api.py')]:
        with open(path) as fin:
            samples[name] = fin.read()

    samples['digits'] = '1234567890' * 100
    print(f"{'':<8} {'chars':>8} {'tokens':>8} {'chars/token':>12}")
    for name, sample in samples.items():
        n = len(TOKENIZER.encode(sample))
        print(f'{name:<8} {len(sample):>8} {n:>8} {len(sample) / n:>12.1f}')

    # Languages
    languages = ['english', 'spanish', 'korean', 'hindi', 'amharic']
    print(f"{'':<8} {'chars':>6} {'gpt2':>6} {'o200k':>6}")
    for language in languages:
        chars, old, new = count_tokens(language)
        print(f'{language:<8} {chars:>6} {old:>6} {new:>6}')

    # Morphologically Rich Languages
    words = {
        '사람은': 'saram-eun', '사람이': 'saram-i', '사람들이': 'saram-deul-i',
        '사람들의': 'saram-deul-ui', '국가가': 'gukga-ga', '국가는': 'gukga-neun'
    }
    for word, sound in words.items(): print(f'{sound:>13}: {pieces(" " + word)}')

    word = ' 국가는'
    print(len(word.encode()), 'bytes,', len(GPT2.encode(word)), 'tokens')
    print([GPT2.decode([i]) for i in GPT2.encode(word)])
