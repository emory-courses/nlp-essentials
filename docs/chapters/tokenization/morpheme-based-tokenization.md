---
title: Morpheme-based Tokenization
status: in-progress
---

# Morpheme-based Tokenization

A **morpheme** is the smallest unit of a language that has a meaning. **Morpheme-based tokenization** splits words into morphemes, so that related words share tokens: "_centers_" becomes "_center_" + "_s_", and the part that carries the main meaning is the same as in "_center_".

## Word Forms

The tokenizer in [Word-based Tokenization](word-based-tokenization) splits [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt) correctly, but it treats every form of a word as a different type. Let us look at the types that start with "_universit_", using its `tokenize_word()`:

<Run>

```python
from src.word_based_tokenization import tokenize_word

tokens = tokenize_word('dat/emory-wiki.txt')
print([token for token in sorted(set(tokens)) if token.lower().startswith('universit')])
```

```text
['Universities', 'University', 'universities', 'university']
```

</Run>

`set()` turns the tokens into a [set](https://docs.python.org/3/tutorial/datastructures.html#sets), which keeps one copy of each item, so it contains the types. A set also quickly checks whether it contains an item.

One noun gives four types, because it varies in two ways: capitalization, used for names and at the beginning of a sentence, and pluralization. Verbs also vary, by tense and aspect: "_study_", "_studies_", "_studied_" and "_studying_".

Most of these forms consist of a **stem**, which carries the main meaning, and **affixes** attached to it. An affix before the stem is a prefix, and one after it is a suffix:

| Word | Prefix | Stem | Suffix |
|---|---|---|---|
| centers | | center | s |
| universities | | university | s |
| international | inter | nation | al |

Affixes do two kinds of work. In **inflection**, they change the grammatical form of a word, such as its number or tense ("_center_" → "_centers_"). In **derivation**, they make a new word, often with a different part of speech ("_nation_" → "_international_"). The spelling of the stem can also change: the "_y_" of "_university_" becomes "_ie_" in "_universities_".

Our goal is to connect the forms of a word. We first replace each form with one common form, and then use that form to split a word into its morphemes.

## Lemma Lexica

**Lemmatization** replaces each word with its **lemma**, the form listed in a dictionary. It needs lexical resources, called **lexica**. Ours are customized for [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt): they contain all of its nouns, verbs and adjectives, its irregular forms, and the rules for its word endings. The function `get_lexica()` loads them from files:

```python showLineNumbers
import json
import os
from types import SimpleNamespace

def get_lexica(res_dir: str) -> list[SimpleNamespace]:
    lexica = []
    for pos in ['verbs', 'nouns', 'adjectives']:
        with open(os.path.join(res_dir, f'{pos}.txt')) as fin: base = set(fin.read().split())
        with open(os.path.join(res_dir, f'{pos}_irregular.json')) as fin: irregular = json.load(fin)
        with open(os.path.join(res_dir, f'{pos}_rules.json')) as fin: rules = json.load(fin)
        lexica.append(SimpleNamespace(pos=pos, base=base, irregular=irregular, rules=rules))
    return lexica
```

* L5: `res_dir` is the directory of the lexica files.
* L7: Load the same three resources for each part of speech.
* L8: The base forms of [verbs](https://github.com/emory-courses/nlp-essentials/blob/main/dat/verbs.txt), [nouns](https://github.com/emory-courses/nlp-essentials/blob/main/dat/nouns.txt) and [adjectives](https://github.com/emory-courses/nlp-essentials/blob/main/dat/adjectives.txt).
* L9: The irregular forms of [verbs](https://github.com/emory-courses/nlp-essentials/blob/main/dat/verbs_irregular.json), [nouns](https://github.com/emory-courses/nlp-essentials/blob/main/dat/nouns_irregular.json) and [adjectives](https://github.com/emory-courses/nlp-essentials/blob/main/dat/adjectives_irregular.json). `json.load()` reads JSON from a file, as `json.loads()` does from a string.
* L10: The rules for the endings of [verbs](https://github.com/emory-courses/nlp-essentials/blob/main/dat/verbs_rules.json), [nouns](https://github.com/emory-courses/nlp-essentials/blob/main/dat/nouns_rules.json) and [adjectives](https://github.com/emory-courses/nlp-essentials/blob/main/dat/adjectives_rules.json).
* L11: A [`SimpleNamespace`](https://docs.python.org/3/library/types.html#types.SimpleNamespace) keeps the part of speech and its three resources in one object, so that each can be read by its name (e.g., `lexicon.base`).

<Run>

```python
lexica = get_lexica('dat/')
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

* The 16 verbs, 80 nouns and 19 adjectives are the base forms of all verbs, nouns and adjectives in the article. The only exceptions are "_be_" and "_have_", which appear only in irregular forms. The article has four irregular forms, and none of them is a noun.
* Each rule has an ending, its replacement, and the suffix that the ending stands for. For example, `['ies', 'y', 's']` turns "_universities_" into "_university_" and the suffix "_s_". Every rule is needed for at least one word of the article: `['i', 'us', 'i']` is there only for "_alumni_".
* An irregular form has no suffix that can be split off, so it has the name of its grammatical feature instead (e.g., `PAST`).

## Lemmatization

The function `analyze()` looks for a word among the verbs first, then among the nouns, and then among the adjectives. It returns the lemma, followed by the suffix or the feature if there is one. The function `lemmatize()` keeps only the lemma:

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

def lemmatize(lexica: list[SimpleNamespace], word: str) -> str:
    return analyze(lexica, word)[0]
```

* L2: Lowercase letters remove the difference in capitalization.
* L4-5: A base form is its own lemma, and an irregular form is looked up.
* L6-8: Replace the ending of the word according to each rule, and accept the result only if it is a base form. [`removesuffix()`](https://docs.python.org/3/library/stdtypes.html#str.removesuffix) returns the word without the ending.
* L9: If no lemma is found, return the word in lowercase letters.
* L12: The lemma is always the first item.

<Run>

```python
examples = {
    'verbs': ['operates', 'cited', 'elected', 'classified', 'leading', 'including', 'has', 'was'],
    'nouns': ['centers', 'universities', 'alumni'],
    'adjectives': ['largest', 'more']
}
for pos, words in examples.items():
    print(pos)
    for word in words: print(f'{word:<12} -> {lemmatize(lexica, word)}')
    print()
```

```text
verbs
operates     -> operate
cited        -> cite
elected      -> elect
classified   -> classify
leading      -> lead
including    -> include
has          -> have
was          -> be

nouns
centers      -> center
universities -> university
alumni       -> alumnus

adjectives
largest      -> large
more         -> many

```

</Run>

* "_has_", "_was_" and "_more_" are irregular forms. All the others follow a rule.
* "_leading_" and "_including_" have the same ending but need different rules: `['ing', '', 'ing']` gives "_lead_", and `['ing', 'e', 'ing']` gives "_include_". Checking the base forms tells which rule is right.

Now let us apply the lemmatizer to the whole article:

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

Our lemmatizer finds the lemma of every word in the article, but it is made for this article and nothing else.

:::info
**Stemming** is a simpler method, which cuts off endings by rules without checking a dictionary. It is fast, but its results are often not words: the widely used [Porter stemmer](https://tartarus.org/martin/PorterStemmer/) turns "_studies_" into "_studi_" and "_university_" into "_univers_".
:::

## Morphemes

Lemmatization connects the forms of a word, but it throws the inflection away: once "_centers_" has become "_center_", the plural is lost. The function `tokenize_morph()` keeps everything that `analyze()` finds, so the suffix or the feature becomes a token of its own:

```python showLineNumbers
def tokenize_morph(lexica: list[SimpleNamespace], word: str) -> list[str]:
    return analyze(lexica, word)
```

* L2: Return the lemma together with its suffix or feature. A word that is its own lemma stays whole (e.g., "_international_").

<Run>

```python
for word in ['centers', 'universities', 'including', 'largest', 'alumni', 'is', 'was']: print(f'{word:<12} -> {tokenize_morph(lexica, word)}')
```

```text
centers      -> ['center', 's']
universities -> ['university', 's']
including    -> ['include', 'ing']
largest      -> ['large', 'est']
alumni       -> ['alumnus', 'i']
is           -> ['be', 'PRESENT']
was          -> ['be', 'PAST']
```

</Run>

* "_universities_", "_including_" and "_largest_" are split correctly although the spelling of their stems changes, because the rules of the lemmatizer restore it.
* "_is_" and "_was_" now share the token "_be_", and the feature keeps the difference between them. Features are written in capital letters, so that they cannot be confused with words, which are all in lowercase letters.

Finally, let us split every token of the article:

<Run>

```python
analyses = [tokenize_morph(lexica, token) for token in tokens]
morphs = [morph for analysis in analyses for morph in analysis]
for name, words in [('lowercase', lowered), ('morphemes', morphs)]:
    print(f'{name:>9}: {len(words)} tokens, {len(set(words))} types')
print()

split = sorted(set('+'.join(analysis) for analysis in analyses if len(analysis) > 1))
print(len(split), split)
```

```text
lowercase: 363 tokens, 189 types
morphemes: 436 tokens, 186 types

45 ['alumnus+i', 'be+PAST', 'be+PRESENT', 'center+s', 'ceo+s', 'cite+ed', 'classify+ed', 'club+s', 'college+s', 'company+s', 'comprise+s', 'country+s', 'division+s', 'elect+ed', 'establish+ed', 'expenditure+s', 'fellow+s', 'found+ed', 'have+PRESENT', 'head+s', 'headquarter+ed', 'hospital+s', 'include+ing', 'institute+s', 'institution+s', 'involve+ed', 'large+est', 'laureate+s', 'lead+ing', 'leader+s', 'many+COMPARATIVE', 'member+s', 'minister+s', 'name+ed', 'operate+s', 'president+s', 'rank+ed', 'rank+ing', 'scholar+s', 'state+s', 'train+ing', 'unit+s', 'unite+ed', 'university+s', 'winner+s']
```

</Run>

* The number of tokens grows from 363 to 436, because every suffix and every feature is a token of its own.
* The number of types drops only from 189 to 186. Eleven types merge with another form of the same word, such as "_centers_" with "_center_", but the five suffixes and the three features are new types. The benefit is small because most words of a short article appear in only one form. In a longer text, more forms of the same word appear, while the number of suffixes and features hardly grows.
* `set()` receives a [generator expression](https://docs.python.org/3/tutorial/classes.html#generator-expressions), which works like a list comprehension but produces its items one at a time instead of creating a list.
* The last line shows all 45 types that are split, which are all the inflected words of the article. "_united_" becomes "_unite_" + "_ed_", not "_unit_" + "_ed_", because the ending "_ed_" is a rule for verbs, and "_unit_" is listed only as a noun.

Morphemes solve one problem of word-based tokenization: the forms of a word are no longer unrelated. This matters because a model has a fixed **vocabulary**, the set of types that it knows, and a word outside it is an **unknown word**. If the vocabulary has "_center_" but not "_centers_", a word-based tokenizer makes "_centers_" an unknown word. With morphemes, it is known as long as "_center_" and "_s_" are in the vocabulary. However, this comes at a cost:

* It needs lexica and rules for the words of a language, and every language needs its own, written by people who know the language well.
* The spelling is not kept: "_university_" + "_s_" does not give back "_universities_". A model that writes text needs tokens that can be joined into the exact words.

[Subword Tokenization](subword-tokenization) avoids both costs: it learns the pieces of words from data, and these pieces can be joined into the exact words.

<Quiz hw="hw2" id="Q4">

**Q4** (0.2 pts): For what kind of language does splitting words into morphemes help the most, and why?

</Quiz>

<Quiz hw="hw2" id="Q5">

**Q5** (0.2 pts): When is it better to reduce words to their lemmas than to keep every morpheme?

</Quiz>

## References

1. Source: [src/morpheme_based_tokenization.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/morpheme_based_tokenization.py).
2. [ELIT Morphological Analyzer](https://github.com/emorynlp/elit-morph_analyzer), a rule-based lemmatizer with much larger lexica.
3. [An algorithm for suffix stripping](https://doi.org/10.1108/eb046814), Porter, Program, 14(3), 1980.
4. [Sets](https://docs.python.org/3/tutorial/datastructures.html#sets), Python documentation.
5. [SimpleNamespace](https://docs.python.org/3/library/types.html#types.SimpleNamespace), Python documentation.
6. [str.removesuffix()](https://docs.python.org/3/library/stdtypes.html#str.removesuffix), Python documentation.
7. [Generator expressions](https://docs.python.org/3/tutorial/classes.html#generator-expressions), Python documentation.
