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
import re
from types import SimpleNamespace

from src.pattern_based_tokenization import tokenize_pattern


def split_suffix(word: str) -> list[str]:
    word = word.lower()
    match = re.fullmatch(r'(\w+)(s|ed|ing|est)', word)
    return list(match.groups()) if match else [word]


def get_lexica() -> list[SimpleNamespace]:
    lexica = []
    for pos in ['verbs', 'nouns', 'adjectives']:
        with open(f'dat/{pos}.txt') as fin: base = set(fin.read().split())
        with open(f'dat/{pos}_irregular.json') as fin: irregular = json.load(fin)
        with open(f'dat/{pos}_rules.json') as fin: rules = json.load(fin)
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


def tokenize_morph(lexica: list[SimpleNamespace], text: str) -> list[str]:
    return [morph for token in tokenize_pattern(text) for morph in analyze(lexica, token)]


if __name__ == '__main__':
    # Word Forms
    with open('dat/emory-wiki.txt') as fin:
        text = fin.read()

    tokens = tokenize_pattern(text)
    types = set(tokens)
    print([token for token in sorted(types) if token.lower().startswith('universit')])

    # Stemming
    for word in ['centers', 'elected', 'leading', 'congress', 'universities', 'cited', 'united', 'was', 'alumni']: print(f'{word:<12} -> {split_suffix(word)}')

    # Lemma Lexica
    lexica = get_lexica()
    for lexicon in lexica:
        print(f'{lexicon.pos}: {len(lexicon.base)} base forms')
        print('irregular:', lexicon.irregular)
        print('rules:', lexicon.rules, end='\n\n')

    # Morphological Analysis
    for word in ['centers', 'congress', 'universities', 'cited', 'united', 'was', 'alumni', 'leading', 'including', 'largest', 'more']: print(f'{word:<12} -> {analyze(lexica, word)}')

    lowered = [token.lower() for token in tokens]
    lemmas = [lemmatize(lexica, token) for token in tokens]
    for name, words in [('original', tokens), ('lowercase', lowered), ('lemmas', lemmas)]:
        print(f'{name:>9}: {len(words)} tokens, {len(set(words))} types')
    print()

    for word in ['walked', 'mountains', 'international']: print(f'{word:<13} -> {lemmatize(lexica, word)}')

    # Morphemes
    morphs = tokenize_morph(lexica, text)
    for name, words in [('lowercase', lowered), ('morphemes', morphs)]:
        print(f'{name:>9}: {len(words)} tokens, {len(set(words))} types')

    analyses = [analyze(lexica, token) for token in lowered]
    split = set('+'.join(analysis) for analysis in analyses if len(analysis) > 1)
    same = split & set('+'.join(split_suffix(token)) for token in lowered)

    print(f'{len(split)} types split with the lexica, {len(same)} of them in the same way with the pattern')
    print(sorted(split - same))
