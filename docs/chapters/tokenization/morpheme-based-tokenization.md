---
title: Morpheme-based Tokenization
status: in-progress
---

# Morpheme-based Tokenization

A **morpheme** is the smallest unit of a language that has a meaning. **Morpheme-based tokenization** splits words into morphemes, so that related words share tokens: "_witches_" becomes "_witch_" + "_es_", and the part that carries the main meaning is the same as in "_witch_".

## Unknown Words

Even a word-based tokenizer that splits every text correctly has a problem. A model has a fixed **vocabulary**, the set of types that it knows, usually collected from the text it is trained on. A word that is not in the vocabulary is an **unknown word**. A traditional solution is to replace all unknown words with one special token, often written as `[UNK]`, but then they all look the same to the model, and whatever they meant is lost.

This happens even to words that a person would recognize. A model that knows "_witch_" but has never seen "_witches_" treats the second as unknown. To connect the two, a tokenizer has to look inside words.

## Stems and Affixes

Most English words consist of a **stem**, which carries the main meaning, and **affixes** attached to it. An affix before the stem is a prefix, and one after it is a suffix:

| Word | Prefix | Stem | Suffix |
|---|---|---|---|
| brainstormed | | brainstorm | ed |
| witches | | witch | es |
| unhappiness | un | happy | ness |

Affixes do two kinds of work. In **inflection**, they change the grammatical form of a word, such as its number or tense ("_witch_" → "_witches_"). In **derivation**, they make a new word, often with a different part of speech ("_happy_" → "_unhappiness_").

The spelling of a stem can also change when an affix is added: the "_y_" of "_happy_" becomes "_i_" in "_unhappiness_".

## Suffix Rules

The simplest morpheme-based tokenizer has a list of suffixes, and splits one off if what remains is a known word:

```python showLineNumbers
suffixes = ['s', 'es', 'ed', 'ing', 'er', 'est', 'ly', 'ful', 'ness']

def split_suffix(word: str, vocab: set[str]) -> list[str]:
    for suffix in suffixes:
        stem = word.removesuffix(suffix)
        if stem != word and stem in vocab: return [stem, suffix]
    return [word]
```

* L5: [`removesuffix()`](https://docs.python.org/3/library/stdtypes.html#str.removesuffix) returns the word without the suffix, or the same word if it does not end with the suffix.
* L6: Split the word only if a suffix was removed and the rest is in the vocabulary.

Let us try it on the unknown words of a long text, [The Chronicles of Narnia](https://github.com/emory-courses/nlp-essentials/blob/main/dat/chronicles_of_narnia.txt), whose punctuation marks are already separated by spaces. The first half gives the vocabulary, and `unknown` holds the tokens of the second half that are not in it:

<Run>

```python
with open('dat/chronicles_of_narnia.txt') as fin:
    tokens = fin.read().split()

half = len(tokens) // 2
vocab = set(tokens[:half])
unknown = [token for token in tokens[half:] if token not in vocab]

split = [word for word in unknown if len(split_suffix(word, vocab)) == 2]
print(len(split), len(unknown))
for word in ['witches', 'groaned', 'thankful', 'gentleness']: print(split_suffix(word, vocab))
```

```text
987 8777
['witch', 'es']
['groan', 'ed']
['thank', 'ful']
['gentle', 'ness']
```

</Run>

With only nine suffixes, 987 of the 8,777 unknown tokens (11%) can be split into a known stem and a suffix. Not all of these splits are right: "_Ring_", for example, becomes "_R_" + "_ing_", because the letter "_R_" is in the vocabulary. The same rules make several kinds of mistakes:

<Run>

```python
for word in ['studies', 'stopped', 'mice', 'bought', 'hoping', 'witness', 'master']: print(split_suffix(word, vocab))
```

```text
['studies']
['stopped']
['mice']
['bought']
['hop', 'ing']
['wit', 'ness']
['mast', 'er']
```

</Run>

* "_studies_" and "_stopped_" are not split, because the spelling of their stems changes.
* "_mice_" and "_bought_" are irregular, so no suffix can be removed.
* "_hoping_" gets the wrong stem, "_hop_" instead of "_hope_".
* "_witness_" and "_master_" are split although they should not be: a witness has nothing to do with "_wit_", nor a master with "_mast_".

Each mistake can be fixed with another rule or a list of exceptions, but the rules keep growing, and every language needs its own rules, exceptions and dictionary, written by people who know the language well.

<Quiz hw="hw2" id="Q3">

**Q3** (0.2 pts): For what kind of language does splitting words into morphemes help the most, and why?

</Quiz>

## Lemmatization

Another way to connect related words is **lemmatization**, which replaces each word with its **lemma**, the form listed in a dictionary. The two methods treat the rest of the word differently:

| Word | Morphemes | Lemma |
|---|---|---|
| witches | witch + es | witch |
| studied | study + ed | study |
| studying | study + ing | study |
| unhappiness | un + happy + ness | unhappiness |

Splitting into morphemes keeps every part of the word. Lemmatization removes inflection, so "_studied_" and "_studying_" become the same token, and the original text can no longer be recovered. It does not undo derivation: "_unhappiness_" is a word of its own in the dictionary, so it is its own lemma.

A **lemmatizer** needs three resources: a dictionary of base forms, a list of irregular forms, and rules that turn an ending into the ending of the base form. Ours has small ones for the verbs and the nouns of the Emory article in [Word-based Tokenization](word-based-tokenization):

```python showLineNumbers
import json

def read_words(path: str) -> set[str]:
    with open(path) as fin:
        return set(fin.read().split())

def read_json(path: str) -> dict | list:
    with open(path) as fin:
        return json.load(fin)

verbs = (read_words('dat/verbs.txt'), read_json('dat/verbs_irregular.json'), read_json('dat/verbs_rules.json'))
nouns = (read_words('dat/nouns.txt'), read_json('dat/nouns_irregular.json'), read_json('dat/nouns_rules.json'))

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
    return find_lemma(word, *verbs) or find_lemma(word, *nouns) or word
```

* L9: `json.load()` reads JSON from a file, as `json.loads()` does from a string.
* L11-12: The three resources of the verbs and of the nouns: the base forms, the irregular forms (e.g., "_bought_" → "_buy_"), and the rules (e.g., "_ies_" → "_y_").
* L15-16: A base form is its own lemma, and an irregular form is looked up.
* L17-20: Replace the ending according to each rule, and accept the result only if it is a base form.
* L25: Try the verbs first, then the nouns, and keep the word if neither has it. The `*` [unpacks](https://docs.python.org/3/tutorial/controlflow.html#unpacking-argument-lists) the three resources into three arguments.

<Run>

```python
for word in ['studies', 'taking', 'bought', 'was', 'mice', 'alumni', 'Universities', 'witness', 'hoping']: print(word, '->', lemmatize(word))
```

```text
studies -> study
taking -> take
bought -> buy
was -> be
mice -> mouse
alumni -> alumnus
Universities -> university
witness -> witness
hoping -> hoping
```

</Run>

* The changed spelling of "_studies_" and the irregular forms "_bought_", "_was_" and "_mice_", which the suffix splitter could not handle, are now correct.
* "_witness_" is left alone, because no rule turns it into a base form.
* "_hoping_" is also left alone, but this is a mistake: "_hope_" is not in our small dictionary.

Applied to the whole article, the lemmatizer reduces the number of types but not the number of tokens:

<Run>

```python
tokens = tokenize('dat/emory-wiki.txt', delims)

lowered = [token.lower() for token in tokens]
lemmas = [lemmatize(token) for token in tokens]
for words in [tokens, lowered, lemmas]: print(len(words), len(set(words)))
```

```text
363 197
363 189
363 179
```

</Run>

Lowercase letters alone merge eight types, such as "_University_" and "_university_", and the lemmas another ten.

A dictionary is not always enough, because the lemma of a word can depend on its sentence. In "_the leaves fell_", the lemma of "_leaves_" is "_leaf_", but in "_she leaves early_", it is "_leave_".

:::info
**Stemming** is a simpler method, which cuts off endings by rules without checking a dictionary. It is fast, but its results are often not words: the widely used [Porter stemmer](https://tartarus.org/martin/PorterStemmer/) turns "_studies_" into "_studi_" and "_university_" into "_univers_".
:::

<Quiz hw="hw2" id="Q4">

**Q4** (0.2 pts): When is it better to reduce words to their lemmas than to keep every morpheme?

</Quiz>

## References

1. Source: [src/morpheme_based_tokenization.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/morpheme_based_tokenization.py).
2. [Unpacking argument lists](https://docs.python.org/3/tutorial/controlflow.html#unpacking-argument-lists), Python documentation.
3. [An algorithm for suffix stripping](https://doi.org/10.1108/eb046814), Porter, Program, 14(3), 1980.
4. [str.removesuffix()](https://docs.python.org/3/library/stdtypes.html#str.removesuffix), Python documentation.
