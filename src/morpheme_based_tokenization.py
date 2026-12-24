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

from src.word_based_tokenization import DELIMS, tokenize

SUFFIXES = ['s', 'es', 'ed', 'ing', 'er', 'est', 'ly', 'ful', 'ness']


def split_suffix(word: str, vocab: set[str]) -> list[str]:
    for suffix in SUFFIXES:
        stem = word.removesuffix(suffix)
        if stem != word and stem in vocab: return [stem, suffix]
    return [word]


def read_words(path: str) -> set[str]:
    with open(path) as fin:
        return set(fin.read().split())


def read_json(path: str) -> dict | list:
    with open(path) as fin:
        return json.load(fin)


VERBS = (read_words('dat/verbs.txt'), read_json('dat/verbs_irregular.json'), read_json('dat/verbs_rules.json'))
NOUNS = (read_words('dat/nouns.txt'), read_json('dat/nouns_irregular.json'), read_json('dat/nouns_rules.json'))


def find_lemma(word: str, base: set[str], irregular: dict[str, str], rules: list[list[str]]) -> str | None:
    if word in base: return word
    if word in irregular: return irregular[word]
    for old, new in rules:
        if word.endswith(old):
            lemma = word.removesuffix(old) + new
            if lemma in base: return lemma
    return None


def lemmatize(word: str) -> str:
    word = word.lower()
    return find_lemma(word, *VERBS) or find_lemma(word, *NOUNS) or word


if __name__ == '__main__':
    # The vocabulary and the unknown words of Word-based Tokenization
    with open('dat/chronicles_of_narnia.txt') as fin:
        tokens = fin.read().split()

    half = len(tokens) // 2
    vocab = set(tokens[:half])
    unknown = [token for token in tokens[half:] if token not in vocab]

    # Suffix Rules
    split = [word for word in unknown if len(split_suffix(word, vocab)) == 2]
    print(len(split), len(unknown))
    for word in ['witches', 'groaned', 'thankful', 'gentleness']: print(split_suffix(word, vocab))
    for word in ['studies', 'stopped', 'mice', 'bought', 'hoping', 'witness', 'master']: print(split_suffix(word, vocab))

    # Lemmatization
    for word in ['studies', 'taking', 'bought', 'was', 'mice', 'alumni', 'Universities', 'witness', 'hoping']: print(word, '->', lemmatize(word))

    tokens = tokenize('dat/emory-wiki.txt', DELIMS)

    lowered = [token.lower() for token in tokens]
    lemmas = [lemmatize(token) for token in tokens]
    for words in [tokens, lowered, lemmas]: print(len(words), len(set(words)))
