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
import os
from types import SimpleNamespace

from src.word_based_tokenization import DELIMS, tokenize_word


def get_lexica(res_dir: str) -> list[SimpleNamespace]:
    lexica = []
    for pos in ['verbs', 'nouns', 'adjectives']:
        with open(os.path.join(res_dir, f'{pos}.txt')) as fin: base = set(fin.read().split())
        with open(os.path.join(res_dir, f'{pos}_irregular.json')) as fin: irregular = json.load(fin)
        with open(os.path.join(res_dir, f'{pos}_rules.json')) as fin: rules = json.load(fin)
        lexica.append(SimpleNamespace(pos=pos, base=base, irregular=irregular, rules=rules))
    return lexica


def analyze(lexica: list[SimpleNamespace], word: str) -> list[str]:
    word = word.lower()
    for lexicon in lexica:
        if word in lexicon.base: return [word]
        if word in lexicon.irregular: return lexicon.irregular[word]
        for ending, replacement, suffix in lexicon.rules:
            lemma = word.removesuffix(ending) + replacement
            if word.endswith(ending) and lemma in lexicon.base: return [lemma, suffix]
    return [word]


def lemmatize(lexica: list[SimpleNamespace], word: str) -> str:
    return analyze(lexica, word)[0]


def tokenize_morph(lexica: list[SimpleNamespace], word: str) -> list[str]:
    return analyze(lexica, word)


if __name__ == '__main__':
    # Word Forms
    tokens = tokenize_word('dat/emory-wiki.txt', DELIMS)
    print([token for token in sorted(set(tokens)) if token.lower().startswith('universit')])

    # Lemma Lexica
    lexica = get_lexica('dat/')
    for lexicon in lexica:
        print(f'{lexicon.pos}: {len(lexicon.base)} base forms')
        print('irregular:', lexicon.irregular)
        print('rules:', lexicon.rules, end='\n\n')

    # Lemmatization
    examples = {
        'verbs': ['operates', 'cited', 'elected', 'classified', 'leading', 'including', 'has', 'was'],
        'nouns': ['centers', 'universities', 'alumni'],
        'adjectives': ['largest', 'more']
    }
    for pos, words in examples.items():
        print(pos)
        for word in words: print(f'{word:<12} -> {lemmatize(lexica, word)}')
        print()

    lowered = [token.lower() for token in tokens]
    lemmas = [lemmatize(lexica, token) for token in tokens]
    for name, words in [('original', tokens), ('lowercase', lowered), ('lemmas', lemmas)]:
        print(f'{name:>9}: {len(words)} tokens, {len(set(words))} types')
    print()

    for word in ['walked', 'mountains', 'international']: print(f'{word:<13} -> {lemmatize(lexica, word)}')

    # Morphemes
    for word in ['centers', 'universities', 'including', 'largest', 'alumni', 'is', 'was']: print(f'{word:<12} -> {tokenize_morph(lexica, word)}')

    analyses = [tokenize_morph(lexica, token) for token in tokens]
    morphs = [morph for analysis in analyses for morph in analysis]
    for name, words in [('lowercase', lowered), ('morphemes', morphs)]:
        print(f'{name:>9}: {len(words)} tokens, {len(set(words))} types')
    print()

    split = sorted(set('+'.join(analysis) for analysis in analyses if len(analysis) > 1))
    print(len(split), split)
