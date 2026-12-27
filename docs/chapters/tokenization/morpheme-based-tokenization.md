---
title: Morpheme-based Tokenization
status: done
---

# Morpheme-based Tokenization

A **morpheme** is the smallest unit of a language that has a meaning. **Morpheme-based tokenization** splits words into morphemes, so that related words share tokens: "_centers_" becomes "_center_" + "_s_", and the part that carries the main meaning is the same as in "_center_".

## Word Forms

The tokenizer in [Pattern-based Tokenization](pattern-based-tokenization) splits [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt) into words, but it treats every form of a word as a different type:

```python showLineNumbers
from src.pattern_based_tokenization import tokenize_pattern

with open('dat/emory-wiki.txt') as fin:
    text = fin.read()

tokens = tokenize_pattern(text)
types = set(tokens)
```

* L7: `set()` turns the tokens into a [set](https://docs.python.org/3/tutorial/datastructures.html#sets), which keeps one copy of each item, so it contains the types. A set also quickly checks whether it contains an item.

Let us look at the types that start with "_universit_":

<Run>

```python
print([token for token in sorted(types) if token.lower().startswith('universit')])
```

```text
['Universities', 'University', 'universities', 'university']
```

</Run>

One noun gives four types, because it varies in two ways: capitalization, used for names and at the beginning of a sentence, and pluralization. Verbs also vary, by person, tense and aspect: "_study_", "_studies_", "_studied_" and "_studying_".

Most of these forms consist of a **stem**, which carries the main meaning, and **affixes** attached to it. An affix before the stem is a prefix, and one after it is a suffix:

| Word | Prefix | Stem | Suffix |
|---|---|---|---|
| centers | | center | s |
| universities | | university | s |
| international | inter | nation | al |

Affixes do two kinds of work. In **inflection**, they change the grammatical form of a word, such as its number or tense ("_center_" → "_centers_"). In **derivation**, they make a new word, often with a different part of speech ("_nation_" → "_international_"). The spelling of the stem can also change: the "_y_" of "_university_" becomes "_ie_" in "_universities_".

Our goal is to split the inflectional suffix from each form, so that all forms of a word share a token.

## Stemming

The simplest way to do this is to cut off the endings of words, which is called **stemming**. The function `split_suffix()` uses a pattern with four common endings:

```python showLineNumbers
import re

def split_suffix(word: str) -> list[str]:
    word = word.lower()
    match = re.fullmatch(r'(\w+)(s|ed|ing|est)', word)
    return list(match.groups()) if match else [word]
```

* L3: `word` is a single word. The function returns a list with the part before the ending and the ending, or with only the word if it has none of the four endings.
* L5: [`fullmatch()`](https://docs.python.org/3/library/re.html#re.fullmatch) checks whether the pattern matches the whole word, from beginning to end. It returns `None` if not.
* L6: `groups()` returns what the two capturing groups have captured: the part before the ending, and the ending.

<Run>

```python
for word in ['centers', 'elected', 'leading', 'congress', 'universities', 'cited', 'united', 'was', 'alumni']: print(f'{word:<12} -> {split_suffix(word)}')
```

```text
centers      -> ['center', 's']
elected      -> ['elect', 'ed']
leading      -> ['lead', 'ing']
congress     -> ['congres', 's']
universities -> ['universitie', 's']
cited        -> ['cit', 'ed']
united       -> ['unit', 'ed']
was          -> ['wa', 's']
alumni       -> ['alumni']
```

</Run>

* "_centers_", "_elected_" and "_leading_" are split as we want.
* "_congress_" has no suffix. Its last "_s_" only looks like one.
* "_universities_" and "_cited_" leave stems that are not words, because the spelling of the stem has changed.
* "_united_" leaves a word, but the wrong one: it is a form of "_unite_", not of "_unit_".
* "_was_" is an irregular form of "_be_", and "_alumni_" is a plural without any of the four endings.

More rules do not solve this. The widely used [Porter stemmer](https://tartarus.org/martin/PorterStemmer/) has many of them, but it still turns "_studies_" into "_studi_" and "_university_" into "_univers_". A pattern sees only the letters, so it cannot tell whether what is left is a word. For that, we need a list of words.

## Lemma Lexica

**Morphological analysis** finds the **lemma** of a word, the form listed in a dictionary, together with its suffix or grammatical feature. It needs lexical resources, called **lexica**. Ours are customized for [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt): they contain its nouns, verbs and adjectives, its irregular forms, and the rules for its word endings. The function `get_lexica()` loads them from files:

```python showLineNumbers
import json
from types import SimpleNamespace

def get_lexica() -> list[SimpleNamespace]:
    lexica = []
    for pos in ['verbs', 'nouns', 'adjectives']:
        with open(f'dat/{pos}.txt') as fin: base = set(fin.read().split())
        with open(f'dat/{pos}_irregular.json') as fin: irregular = json.load(fin)
        with open(f'dat/{pos}_rules.json') as fin: rules = json.load(fin)
        lexica.append(SimpleNamespace(pos=pos, base=base, irregular=irregular, rules=rules))
    return lexica
```

* L4: The function has no parameters. It returns a list with one lexicon for each part of speech.
* L6: Load the same three resources for each part of speech.
* L7: The base forms of [verbs](https://github.com/emory-courses/nlp-essentials/blob/main/dat/verbs.txt), [nouns](https://github.com/emory-courses/nlp-essentials/blob/main/dat/nouns.txt) and [adjectives](https://github.com/emory-courses/nlp-essentials/blob/main/dat/adjectives.txt). They tell whether what is left without an ending is a word.
* L8: The irregular forms of [verbs](https://github.com/emory-courses/nlp-essentials/blob/main/dat/verbs_irregular.json), [nouns](https://github.com/emory-courses/nlp-essentials/blob/main/dat/nouns_irregular.json) and [adjectives](https://github.com/emory-courses/nlp-essentials/blob/main/dat/adjectives_irregular.json). `json.load()` reads JSON from a file, as `json.loads()` does from a string.
* L9: The rules for the endings of [verbs](https://github.com/emory-courses/nlp-essentials/blob/main/dat/verbs_rules.json), [nouns](https://github.com/emory-courses/nlp-essentials/blob/main/dat/nouns_rules.json) and [adjectives](https://github.com/emory-courses/nlp-essentials/blob/main/dat/adjectives_rules.json). They also restore the spelling of the base form.
* L10: A [`SimpleNamespace`](https://docs.python.org/3/library/types.html#types.SimpleNamespace) keeps the part of speech and its three resources in one object, so that each can be read by its name (e.g., `lexicon.base`).

<Run>

```python
lexica = get_lexica()
for lexicon in lexica:
    print(f'{lexicon.pos}: {len(lexicon.base)} base forms')
    print('irregular:', lexicon.irregular)
    print('rules:', lexicon.rules, end='\n\n')
```

```text
verbs: 16 base forms
irregular: {'has': ['have', 'PRESENT'], 'is': ['be', 'PRESENT'], 'was': ['be', 'PAST']}
rules: [['ied', 'y', 'ed'], ['ed', '', 'ed'], ['s', '', 's'], ['d', '', 'ed'], ['ing', '', 'ing'], ['ing', 'e', 'ing']]

nouns: 80 base forms
irregular: {}
rules: [['ies', 'y', 's'], ['s', '', 's'], ['i', 'us', 'i']]

adjectives: 19 base forms
irregular: {'more': ['many', 'COMPARATIVE']}
rules: [['est', 'e', 'est']]

```

</Run>

* The 16 verbs, 80 nouns and 19 adjectives are the base forms of the verbs, nouns and adjectives in the article. "_be_" and "_have_" are not listed, because they appear only in irregular forms. The article has four irregular forms, and none of them is a noun.
* Each rule has an ending, its replacement, and the suffix that the ending stands for. For example, `['ies', 'y', 's']` turns "_universities_" into "_university_" and the suffix "_s_". Every rule is needed for at least one word of the article: `['i', 'us', 'i']` is there only for "_alumni_".
* An irregular form has no suffix that can be split off, so it has the name of its grammatical feature instead (e.g., `PAST`).

<Quiz hw="hw2" id="Q4">

**Q4** (0.2 pts): Our lexica cover only inflection. If we also split derived words (e.g., "_national_" into "_nation_" + "_al_"), more words would share tokens. Why could this mislead a model, and why is it less of a problem for inflection?

</Quiz>

## Morphological Analysis

The function `analyze()` looks for a word among the verbs first, then among the nouns, and then among the adjectives:

```python showLineNumbers
def analyze(lexica: list[SimpleNamespace], word: str) -> list[str]:
    word = word.lower()
    for lexicon in lexica:
        if word in lexicon.base: return [word]
        if word in lexicon.irregular: return lexicon.irregular[word]
        for ending, replacement, suffix in lexicon.rules:
            lemma = word.removesuffix(ending) + replacement
            if word.endswith(ending) and lemma in lexicon.base: return [lemma, suffix]
    return [word]
```

* L1: `lexica` is the list that `get_lexica()` returns, and `word` is the word to analyze. The function returns a list with the lemma, followed by the suffix or the feature if there is one.
* L2: Lowercase letters remove the difference in capitalization.
* L4-5: A base form is its own lemma, and an irregular form is looked up.
* L6-8: Replace the ending of the word according to each rule, and accept the result only if it is a base form. [`removesuffix()`](https://docs.python.org/3/library/stdtypes.html#str.removesuffix) returns the word without the ending.
* L9: If no lemma is found, return the word in lowercase letters.

<Run>

```python
for word in ['centers', 'congress', 'universities', 'cited', 'united', 'was', 'alumni', 'leading', 'including', 'largest', 'more']: print(f'{word:<12} -> {analyze(lexica, word)}')
```

```text
centers      -> ['center', 's']
congress     -> ['congress']
universities -> ['university', 's']
cited        -> ['cite', 'ed']
united       -> ['unite', 'ed']
was          -> ['be', 'PAST']
alumni       -> ['alumnus', 'i']
leading      -> ['lead', 'ing']
including    -> ['include', 'ing']
largest      -> ['large', 'est']
more         -> ['many', 'COMPARATIVE']
```

</Run>

* "_congress_" stays whole, because "_congres_" is not a base form.
* "_universities_" and "_cited_" are split correctly although the spelling of their stems changes, because the rules restore it.
* "_united_" becomes "_unite_" + "_ed_", not "_unit_" + "_ed_", because the ending "_ed_" is a rule for verbs, and "_unit_" is listed only as a noun.
* "_was_" and "_more_" are irregular forms, so they get a feature instead of a suffix. "_is_" shares the lemma "_be_" with "_was_", but has the feature `PRESENT`. Features are written in capital letters, so that they cannot be confused with words, which are all in lowercase letters.
* "_leading_" and "_including_" have the same ending but need different rules: `['ing', '', 'ing']` gives "_lead_", and `['ing', 'e', 'ing']` gives "_include_". Checking the base forms tells which rule is right.

**Lemmatization** keeps only the lemma, as the function `lemmatize()` does:

```python showLineNumbers
def lemmatize(lexica: list[SimpleNamespace], word: str) -> str:
    return analyze(lexica, word)[0]
```

* L1: The parameters are the same as those of `analyze()`, but the function returns only the lemma, as a string.
* L2: The lemma is always the first item.

Let us apply it to the whole article:

<Run>

```python
lowered = [token.lower() for token in tokens]
lemmas = [lemmatize(lexica, token) for token in tokens]
for name, words in [('original', tokens), ('lowercase', lowered), ('lemmas', lemmas)]:
    print(f'{name:>9}: {len(words)} tokens, {len(set(words))} types')
print()

for word in ['walked', 'mountains', 'international']: print(f'{word:<13} -> {lemmatize(lexica, word)}')
```

```text
 original: 363 tokens, 197 types
lowercase: 363 tokens, 189 types
   lemmas: 363 tokens, 178 types

walked        -> walked
mountains     -> mountains
international -> international
```

</Run>

* The number of tokens stays at 363, but the number of types drops from 197 to 189 with lowercase letters, and to 178 with lemmas. All four forms of "_university_" are now one type.
* The verb "_walked_" and the noun "_mountains_" do not appear in the article, so our lexica do not have their base forms, and the words are left as they are.
* The adjective "_international_" appears in the article, and is correctly left as it is. Lemmatization removes only inflection, but this word is made from "_nation_" by derivation, so it is its own lemma.

## Morphemes

The function `tokenize_morph()` applies the analysis to a whole text, and makes each part of it a token:

```python showLineNumbers
def tokenize_morph(lexica: list[SimpleNamespace], text: str) -> list[str]:
    return [morph for token in tokenize_pattern(text) for morph in analyze(lexica, token)]
```

* L1: `lexica` is the list that `get_lexica()` returns, and `text` is the text to split. The function returns the lemmas, suffixes and features of all words in one list.
* L2: Split the text into words with the pattern, and each word into its lemma and its suffix or feature. Derived words stay whole (e.g., "_international_"), because our lexica cover only inflection.

<Run>

```python
morphs = tokenize_morph(lexica, text)
for name, words in [('lowercase', lowered), ('morphemes', morphs)]:
    print(f'{name:>9}: {len(words)} tokens, {len(set(words))} types')
```

```text
lowercase: 363 tokens, 189 types
morphemes: 436 tokens, 186 types
```

</Run>

* The number of tokens grows from 363 to 436, because every suffix and every feature is a token of its own.
* The number of types drops only from 189 to 186. Eleven types merge with another form of the same word, such as "_centers_" with "_center_", but the five suffixes and the three features are new types. The benefit is small because most words of a short article appear in only one form. In a longer text, more forms of the same word appear, while the number of suffixes and features hardly grows.

Finally, let us check how many of these splits `split_suffix()` also finds:

<Run>

```python
analyses = [analyze(lexica, token) for token in lowered]
split = set('+'.join(analysis) for analysis in analyses if len(analysis) > 1)
same = split & set('+'.join(split_suffix(token)) for token in lowered)

print(f'{len(split)} types split with the lexica, {len(same)} of them in the same way with the pattern')
print(sorted(split - same))
```

```text
45 types split with the lexica, 30 of them in the same way with the pattern
['alumnus+i', 'be+PAST', 'be+PRESENT', 'cite+ed', 'classify+ed', 'company+s', 'country+s', 'have+PRESENT', 'include+ing', 'involve+ed', 'large+est', 'many+COMPARATIVE', 'name+ed', 'unite+ed', 'university+s']
```

</Run>

* `set()` receives a [generator expression](https://docs.python.org/3/tutorial/classes.html#generator-expressions), which works like a list comprehension but produces its items one at a time instead of creating a list.
* For two sets, `&` keeps the items that are in both, and `-` keeps those that are only in the first.
* The last line lists the 15 types that the pattern does not split in the same way. In all of them, the spelling of the stem changes, or the form is irregular.
* The pattern also makes the opposite mistake, which is not counted here: it cuts words that have no suffix, such as "_tuberculosis_", "_Rhodes_" and "_as_".
* The lexica are not perfect either. "_Training_" and "_Ranking_" are nouns in names in the article, but they are split into "_train_" + "_ing_" and "_rank_" + "_ing_", because our lexica list only the verbs.

Morphemes solve a problem that word-based and pattern-based tokenization share: the forms of a word are no longer unrelated. This matters because a model has a fixed **vocabulary**, the set of types that it knows, and a word outside it is an **unknown word**. If the vocabulary has "_center_" but not "_centers_", both of these tokenizers make "_centers_" an unknown word. With morphemes, it is known as long as "_center_" and "_s_" are in the vocabulary. However, this comes at a cost:

* It needs lexica and rules for the words of a language, and every language needs its own, written by people who know the language well.
* The spelling is not kept: "_university_" + "_s_" does not give back "_universities_". A model that writes text needs tokens that can be joined into the exact words.

[Subword Tokenization](subword-tokenization) avoids both costs: it learns the pieces of words from data, and these pieces can be joined into the exact words.

<Quiz hw="hw2" id="Q5">

**Q5** (0.2 pts): The tokenizers of LLMs learn their tokens from data. When would you still give a tokenizer a lexicon made by people, and why?

</Quiz>

## References

1. Source: [src/morpheme_based_tokenization.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/morpheme_based_tokenization.py).
2. [ELIT Morphological Analyzer](https://github.com/emorynlp/elit-morph_analyzer), a rule-based lemmatizer with much larger lexica.
3. [An algorithm for suffix stripping](https://doi.org/10.1108/eb046814), Porter, Program, 14(3), 1980.
4. [Sets](https://docs.python.org/3/tutorial/datastructures.html#sets), Python documentation.
5. [re.fullmatch()](https://docs.python.org/3/library/re.html#re.fullmatch), Python documentation.
6. [SimpleNamespace](https://docs.python.org/3/library/types.html#types.SimpleNamespace), Python documentation.
7. [str.removesuffix()](https://docs.python.org/3/library/stdtypes.html#str.removesuffix), Python documentation.
8. [Generator expressions](https://docs.python.org/3/tutorial/classes.html#generator-expressions), Python documentation.
