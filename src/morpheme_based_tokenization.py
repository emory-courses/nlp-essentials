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

SUFFIXES = ['s', 'ed', 'ing']


def get_lexica(res_dir: str) -> SimpleNamespace:
    with open(os.path.join(res_dir, 'nouns.txt')) as fin: nouns = {noun.strip() for noun in fin}
    with open(os.path.join(res_dir, 'verbs.txt')) as fin: verbs = {verb.strip() for verb in fin}
    with open(os.path.join(res_dir, 'nouns_irregular.json')) as fin: nouns_irregular = json.load(fin)
    with open(os.path.join(res_dir, 'verbs_irregular.json')) as fin: verbs_irregular = json.load(fin)
    with open(os.path.join(res_dir, 'nouns_rules.json')) as fin: nouns_rules = json.load(fin)
    with open(os.path.join(res_dir, 'verbs_rules.json')) as fin: verbs_rules = json.load(fin)

    return SimpleNamespace(
        nouns=nouns,
        verbs=verbs,
        nouns_irregular=nouns_irregular,
        verbs_irregular=verbs_irregular,
        nouns_rules=nouns_rules,
        verbs_rules=verbs_rules
    )


def lemmatize(lexica: SimpleNamespace, word: str) -> str:
    def aux(word: str, vocabs: set[str], irregular: dict[str, str], rules: list[tuple[str, str]]):
        lemma = irregular.get(word, None)
        if lemma is not None: return lemma

        for p, s in rules:
            if not word.endswith(p): continue
            lemma = word[:-len(p)] + s
            if lemma in vocabs: return lemma

        return None

    word = word.lower()
    lemma = aux(word, lexica.verbs, lexica.verbs_irregular, lexica.verbs_rules)

    if lemma is None:
        lemma = aux(word, lexica.nouns, lexica.nouns_irregular, lexica.nouns_rules)

    return lemma if lemma else word


def tokenize_morph(lexica: SimpleNamespace, word: str) -> list[str]:
    word = word.lower()
    lemma = lemmatize(lexica, word)
    if lemma == word or word in lexica.verbs_irregular or word in lexica.nouns_irregular: return [word]

    for suffix in SUFFIXES:
        if word.endswith(suffix): return [lemma, suffix]

    return [word]


if __name__ == '__main__':
    # Word Forms
    tokens = tokenize_word('dat/emory-wiki.txt', DELIMS)
    print([token for token in sorted(set(tokens)) if token.lower().startswith('universit')])

    # Lemma Lexica
    lexica = get_lexica('dat/')
    print(len(lexica.nouns), len(lexica.verbs))
    print(lexica.nouns_irregular)
    print(lexica.verbs_irregular)
    print(lexica.nouns_rules)
    print(lexica.verbs_rules)

    # Lemmatization
    nouns = ['studies', 'crosses', 'areas', 'gentlemen', 'vertebrae', 'alumni', 'children', 'crises']
    print([(word, lemmatize(lexica, word)) for word in nouns])

    verbs = ['applies', 'cried', 'pushes', 'entered', 'takes', 'heard', 'lying', 'studying', 'taking', 'drawn', 'clung', 'was', 'bought']
    print([(word, lemmatize(lexica, word)) for word in verbs])

    lowered = [token.lower() for token in tokens]
    lemmas = [lemmatize(lexica, token) for token in tokens]
    for words in [tokens, lowered, lemmas]: print(len(words), len(set(words)))
    print([lemmatize(lexica, word) for word in ['Universities', 'heads', 'largest', 'found']])

    # Morphemes
    for word in ['centers', 'universities', 'including', 'united', 'was', 'heads', 'international']: print(word, '->', tokenize_morph(lexica, word))

    morphs = [morph for token in tokens for morph in tokenize_morph(lexica, token)]
    for words in [lowered, morphs]: print(len(words), len(set(words)))

    types = sorted(set(lowered))
    split = [word for word in types if len(tokenize_morph(lexica, word)) > 1]
    missed = [word for word in types if word not in split and lemmatize(lexica, word) != word]
    print(len(split), ['+'.join(tokenize_morph(lexica, word)) for word in split])
    print(len(missed), missed)
