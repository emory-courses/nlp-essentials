---
title: Morpheme-based Tokenization
status: in-progress
---

# Morpheme-based Tokenization

A **morpheme** is the smallest unit of a language that has a meaning. **Morpheme-based tokenization** splits words into morphemes, so that related words share tokens: "_centers_" becomes "_center_" + "_s_", and the part that carries the main meaning is the same as in "_center_".

## Word Forms

The tokenizer in [Word-based Tokenization](word-based-tokenization) splits the Emory article correctly, but it treats every form of a word as a different type. Let us look at the types that start with "_universit_", using the same `tokenize_word()` and `delims`:

<Run>

```python
tokens = tokenize_word('dat/emory-wiki.txt', delims)
print([token for token in sorted(set(tokens)) if token.lower().startswith('universit')])
```

```text
['Universities', 'University', 'universities', 'university']
```

</Run>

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

**Lemmatization** replaces each word with its **lemma**, the form listed in a dictionary. It needs lexical resources (_lexica_), which `get_lexica()` loads from files:

```python showLineNumbers
import json
import os
from types import SimpleNamespace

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
```

* L5: `res_dir` is the directory of the lexica files.
* L6-7: Base forms of [nouns](https://github.com/emory-courses/nlp-essentials/blob/main/dat/nouns.txt) and [verbs](https://github.com/emory-courses/nlp-essentials/blob/main/dat/verbs.txt), one per line. The braces are a [set comprehension](https://docs.python.org/3/tutorial/datastructures.html#sets), which works like a list comprehension but makes a set.
* L8-9: Irregular forms of [nouns](https://github.com/emory-courses/nlp-essentials/blob/main/dat/nouns_irregular.json) and [verbs](https://github.com/emory-courses/nlp-essentials/blob/main/dat/verbs_irregular.json) with their lemmas. `json.load()` reads JSON from a file, as `json.loads()` does from a string.
* L10-11: Rules for the endings of [nouns](https://github.com/emory-courses/nlp-essentials/blob/main/dat/nouns_rules.json) and [verbs](https://github.com/emory-courses/nlp-essentials/blob/main/dat/verbs_rules.json).
* L13: A [`SimpleNamespace`](https://docs.python.org/3/library/types.html#types.SimpleNamespace) keeps the six resources in one object, so that each can be read by its name (e.g., `lexica.nouns`).

<Run>

```python
lexica = get_lexica('dat/')
print(len(lexica.nouns), len(lexica.verbs))
print(lexica.nouns_irregular)
print(lexica.verbs_irregular)
print(lexica.nouns_rules)
print(lexica.verbs_rules)
```

```text
91 27
{'children': 'child', 'crises': 'crisis', 'mice': 'mouse'}
{'is': 'be', 'was': 'be', 'has': 'have', 'had': 'have', 'bought': 'buy'}
[['ies', 'y'], ['es', ''], ['s', ''], ['men', 'man'], ['ae', 'a'], ['i', 'us']]
[['ies', 'y'], ['ied', 'y'], ['es', ''], ['ed', ''], ['s', ''], ['d', ''], ['ying', 'ie'], ['ing', ''], ['ing', 'e'], ['n', ''], ['ung', 'ing']]
```

</Run>

* The lexica are small: 91 base nouns and 27 base verbs, chosen for this article and a few examples.
* Each rule has an ending and its replacement. For example, `['ies', 'y']` turns "_universities_" into "_university_".

## Lemmatization

The function `lemmatize()` looks for the lemma of a word among the verbs first, and then among the nouns:

```python showLineNumbers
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
```

* L2: `aux()` is a function defined inside another function, because only `lemmatize()` needs it.
* L3-4: If the word is an irregular form, return its lemma. [`get()`](https://docs.python.org/3/library/stdtypes.html#dict.get) returns `None` if the word is not in the dictionary.
* L6-9: Go through the rules that match the ending of the word, replace the ending, and accept the result only if it is a base form.
* L13: Lowercase letters remove the difference in capitalization.
* L19: If no lemma is found, return the word in lowercase letters.

<Run>

```python
nouns = ['studies', 'crosses', 'areas', 'gentlemen', 'vertebrae', 'alumni', 'children', 'crises']
print([(word, lemmatize(lexica, word)) for word in nouns])

verbs = ['applies', 'cried', 'pushes', 'entered', 'takes', 'heard', 'lying', 'studying', 'taking', 'drawn', 'clung', 'was', 'bought']
print([(word, lemmatize(lexica, word)) for word in verbs])
```

```text
[('studies', 'study'), ('crosses', 'cross'), ('areas', 'area'), ('gentlemen', 'gentleman'), ('vertebrae', 'vertebra'), ('alumni', 'alumnus'), ('children', 'child'), ('crises', 'crisis')]
[('applies', 'apply'), ('cried', 'cry'), ('pushes', 'push'), ('entered', 'enter'), ('takes', 'take'), ('heard', 'hear'), ('lying', 'lie'), ('studying', 'study'), ('taking', 'take'), ('drawn', 'draw'), ('clung', 'cling'), ('was', 'be'), ('bought', 'buy')]
```

</Run>

* "_children_", "_crises_", "_was_" and "_bought_" are irregular forms. All the others follow a rule, even unusual ones such as "_vertebrae_" and "_clung_".
* "_studying_" and "_taking_" have the same ending but need different rules: `['ing', '']` gives "_study_", and `['ing', 'e']` gives "_take_". Checking the base forms tells which rule is right.

Now let us apply the lemmatizer to the whole article:

<Run>

```python
lowered = [token.lower() for token in tokens]
lemmas = [lemmatize(lexica, token) for token in tokens]
for words in [tokens, lowered, lemmas]: print(len(words), len(set(words)))
print([lemmatize(lexica, word) for word in ['Universities', 'heads', 'largest', 'found']])
```

```text
363 197
363 189
363 179
['university', 'heads', 'largest', 'found']
```

</Run>

* The number of tokens stays at 363, but the number of types drops from 197 to 189 with lowercase letters, and to 179 with lemmas. All four forms of "_university_" are now one type.
* "_heads_" and "_largest_" are left as they are, because neither "_head_" nor "_large_" is in our lexica.
* "_found_" is a base form, as in "_to found a college_". However, in "_she found a coin_", its lemma is "_find_". A dictionary is not enough here, because the lemma depends on the sentence.

:::info
**Stemming** is a simpler method, which cuts off endings by rules without checking a dictionary. It is fast, but its results are often not words: the widely used [Porter stemmer](https://tartarus.org/martin/PorterStemmer/) turns "_studies_" into "_studi_" and "_university_" into "_univers_".
:::

## Morphemes

Lemmatization connects the forms of a word, but it throws the inflection away: once "_centers_" has become "_center_", the plural is lost. The function `tokenize_morph()` keeps it. It uses the lemma as the stem, and adds the suffix as a token of its own:

```python showLineNumbers
suffixes = ['s', 'ed', 'ing']

def tokenize_morph(lexica: SimpleNamespace, word: str) -> list[str]:
    word = word.lower()
    lemma = lemmatize(lexica, word)
    if lemma == word or word in lexica.verbs_irregular or word in lexica.nouns_irregular: return [word]

    for suffix in suffixes:
        if word.endswith(suffix): return [lemma, suffix]

    return [word]
```

* L6: Keep the word whole if it is its own lemma or an irregular form. Otherwise, "_is_" and "_was_" would both become "_be_" + "_s_".
* L8-9: Return the lemma and the suffix with which the word ends.
* L11: Keep the word whole if it ends with none of the suffixes.

<Run>

```python
for word in ['centers', 'universities', 'including', 'united', 'was', 'heads', 'international']: print(word, '->', tokenize_morph(lexica, word))
```

```text
centers -> ['center', 's']
universities -> ['university', 's']
including -> ['include', 'ing']
united -> ['united']
was -> ['was']
heads -> ['heads']
international -> ['international']
```

</Run>

* "_universities_" and "_including_" are split correctly although the spelling of their stems changes, because the rules of the lemmatizer restore it.
* "_united_" stays whole, although "_unit_" is in our lexica. The ending "_ed_" is a rule for verbs, and "_unit_" is listed only as a noun.
* "_heads_" and "_international_" also stay whole, because the lexica do not cover them.

Finally, let us split every token of the article:

<Run>

```python
morphs = [morph for token in tokens for morph in tokenize_morph(lexica, token)]
for words in [lowered, morphs]: print(len(words), len(set(words)))

types = sorted(set(lowered))
split = [word for word in types if len(tokenize_morph(lexica, word)) > 1]
missed = [word for word in types if word not in split and lemmatize(lexica, word) != word]
print(len(split), ['+'.join(tokenize_morph(lexica, word)) for word in split])
print(len(missed), missed)
```

```text
363 189
410 183
36 ['center+s', 'ceo+s', 'cite+ed', 'classify+ed', 'club+s', 'college+s', 'company+s', 'country+s', 'division+s', 'elect+ed', 'establish+ed', 'expenditure+s', 'fellow+s', 'found+ed', 'headquarter+ed', 'hospital+s', 'include+ing', 'institute+s', 'institution+s', 'involve+ed', 'laureate+s', 'leader+s', 'lead+ing', 'member+s', 'minister+s', 'name+ed', 'operate+s', 'president+s', 'rank+ed', 'rank+ing', 'scholar+s', 'state+s', 'train+ing', 'unit+s', 'university+s', 'winner+s']
4 ['alumni', 'has', 'is', 'was']
```

</Run>

* The number of tokens grows from 363 to 410, because every suffix is a token of its own. The number of types drops from 189 to 183, because the forms of a word now share their stem, and different words share their suffixes.
* All 36 splits are correct. Only four words are changed by the lemmatizer but not split: three irregular forms, and "_alumni_", whose ending is not in our list of suffixes.

A model has a fixed **vocabulary**, the set of types that it knows, and a word outside it is an **unknown word**. With morphemes, "_centers_" is not unknown if "_center_" and "_s_" are in the vocabulary. However, two problems remain:

* Words that the lexica do not cover stay whole. More words and rules would help, but every language needs its own, written by people who know the language well.
* The spelling is not kept: "_university_" + "_s_" does not give back "_universities_". A model that writes text needs tokens that can be joined into the exact words.

The tokenizers of LLMs solve both without a dictionary, in two steps: [Pattern-based Tokenization](pattern-based-tokenization) splits a text without losing any character, and [Subword Tokenization](subword-tokenization) learns the pieces of words from data.

<Quiz hw="hw2" id="Q3">

**Q3** (0.2 pts): For what kind of language does splitting words into morphemes help the most, and why?

</Quiz>

<Quiz hw="hw2" id="Q4">

**Q4** (0.2 pts): When is it better to reduce words to their lemmas than to keep every morpheme?

</Quiz>

## References

1. Source: [src/morpheme_based_tokenization.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/morpheme_based_tokenization.py).
2. [ELIT Morphological Analyzer](https://github.com/emorynlp/elit-morph_analyzer), a rule-based lemmatizer with much larger lexica.
3. [An algorithm for suffix stripping](https://doi.org/10.1108/eb046814), Porter, Program, 14(3), 1980.
4. [Set comprehensions](https://docs.python.org/3/tutorial/datastructures.html#sets), Python documentation.
5. [SimpleNamespace](https://docs.python.org/3/library/types.html#types.SimpleNamespace), Python documentation.
6. [dict.get()](https://docs.python.org/3/library/stdtypes.html#dict.get), Python documentation.
