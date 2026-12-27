---
title: Word-based Tokenization
status: done
---

# Word-based Tokenization

**Tokenization** splits a text into [tokens](../large_language_models/llm-foundations#text-into-tokens), the pieces that a language model reads. The most natural piece is a word, and **word-based tokenization** makes every word and every punctuation mark a token. This sounds simple, but real text is full of special cases.

## Whitespace

Our goal is a tokenizer that handles every word of the following text correctly. It comes from the Wikipedia article about Emory University ([dat/emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt)), where the numbers in brackets are references:

<details>

<summary>Emory University (as of 2023-10-18)</summary>

<div className="wrap-text">

```
Emory University is a private research university in Atlanta, Georgia. Founded in 1836 as Emory College by the Methodist Episcopal Church and named in honor of Methodist bishop John Emory.[18]

Emory University has nine academic divisions. Emory Healthcare is the largest healthcare system in the state of Georgia[19] and comprises seven major hospitals, including Emory University Hospital and Emory University Hospital Midtown.[20] The university operates the Winship Cancer Institute, Yerkes National Primate Research Center, and many disease and vaccine research centers.[21][22] Emory University is the leading coordinator of the U.S. Health Department's National Ebola Training and Education Center.[23] The university is one of four institutions involved in the NIAID's Tuberculosis Research Units Program.[24] The International Association of National Public Health Institutes is headquartered at the university.[25]

Emory University has the 15th-largest endowment among U.S. colleges and universities.[9] The university is classified among "R1: Doctoral Universities - Very high research activity"[26] and is cited for high scientific performance and citation impact in the CWTS Leiden Ranking.[27] The National Science Foundation ranked the university 36th among academic institutions in the United States for research and development (R&D) expenditures.[28][29] In 1995 Emory University was elected to the Association of American Universities, an association of the 65 leading research universities in the United States and Canada.[5]

Emory faculty and alumni include 2 Prime Ministers, 9 university presidents, 11 members of the United States Congress, 2 Nobel Peace Prize laureates, a Vice President of the United States, a United States Speaker of the House, and a United States Supreme Court Justice. Other notable alumni include 21 Rhodes Scholars and 6 Pulitzer Prize winners, as well as Emmy Award winners, MacArthur Fellows, CEOs of Fortune 500 companies, heads of state and other leaders in foreign government.[30] Emory has more than 149,000 alumni, with 75 alumni clubs established worldwide in 20 countries.[31][32][33]
```

</div>

</details>

In English, spaces already separate most words, so the simplest tokenizer splits the text on spaces:

```python showLineNumbers
from collections import Counter

with open('dat/emory-wiki.txt') as fin:
    words = fin.read().split()

counts = Counter(words)
```

* L4: Split the text on whitespace (spaces, tabs and line breaks) into a list of strings.
* L6: Count how many times each string appears. A [`Counter`](https://docs.python.org/3/library/collections.html#collections.Counter) is a dictionary whose keys are the items and whose values are their counts.

<Run>

```python
print(f'{len(words)} tokens, {len(counts)} types')
print(counts.most_common(5))
print(counts.most_common()[-5:])
```

```text
305 tokens, 180 types
[('the', 18), ('and', 15), ('of', 12), ('Emory', 11), ('in', 10)]
[('clubs', 1), ('established', 1), ('worldwide', 1), ('20', 1), ('countries.[31][32][33]', 1)]
```

</Run>

* `len(words)` is the number of word tokens, and `len(counts)` is the number of word types. A **word token** is one occurrence of a word in a text, and a **word type** is a distinct word, however often it occurs. The article has 305 tokens but only 180 types, because many words occur more than once.
* `most_common(5)` returns the five most frequent types with their counts. "_the_" alone accounts for 18 tokens.
* `most_common()[-5:]` gives five of the least frequent types. Without a number, `most_common()` returns all types, from the most to the least frequent. A [negative index](https://docs.python.org/3/library/stdtypes.html#common-sequence-operations) counts from the end of a list, so `[-1]` is the last item, and `[-5:]` takes everything from the fifth-to-last item to the end.

One of the least frequent types reveals a problem: "_countries.[31][32][33]_" is the word "_countries_" with a period and three references still attached. For the same reason, "_States,_" and "_States_" are counted as two types.

## Delimiters

Punctuation marks can be used as **delimiters**, characters at which a word is split. The function `delimit()` splits a word at every delimiter, and keeps each delimiter as a token of its own:

```python showLineNumbers
import string

def delimit(word: str) -> list[str]:
    tokens = ['']
    for c in word:
        if c in string.punctuation: tokens.extend([c, ''])
        else: tokens[-1] += c
    return [token for token in tokens if token]
```

* L3: `word` is one of the words that `split()` returns. The function returns its tokens as a list of strings.
* L4: Start with one empty token.
* L6: The delimiters are the characters in [`string.punctuation`](https://docs.python.org/3/library/string.html#string.punctuation), a string of 32 punctuation marks and symbols. A delimiter becomes a token of its own, followed by a new empty token for the characters after it. `extend()` adds every item of a list to the end of another list.
* L7: Any other character is added to the last token.
* L8: Leave out the tokens that are still empty, such as the one after a delimiter at the end of the word.

The run splits every word of the article, and counts the tokens again:

<Run>

```python
tokens = [token for word in words for token in delimit(word)]
counts = Counter(tokens)

print(f'{len(tokens)} tokens, {len(counts)} types')
print(counts.most_common()[-10:])
```

```text
411 tokens, 201 types
[('000', 1), ('with', 1), ('75', 1), ('clubs', 1), ('established', 1), ('worldwide', 1), ('countries', 1), ('31', 1), ('32', 1), ('33', 1)]
```

</Run>

* The list comprehension for `tokens` has two loops: for each word, and for each token of that word.
* The article now has 411 tokens instead of 305, because every delimiter is a token of its own. The number of types also grows, from 180 to 201, because the delimiters and the pieces of numbers, references, abbreviations and possessives are new types.
* Among the least frequent types, "_countries_" is now a clean word. However, "_31_", "_32_" and "_33_" have lost their brackets, so they look like ordinary numbers, and "_000_" is only a part of a number.

To see where such pieces come from, let us look at six words of the article:

<Run>

```python
examples = ["Department's", 'activity"[26]', 'centers.[21][22]', '149,000', 'U.S.', '(R&D)']
for word in examples: print(f'{word:<17}', delimit(word))
```

```text
Department's      ['Department', "'", 's']
activity"[26]     ['activity', '"', '[', '26', ']']
centers.[21][22]  ['centers', '.', '[', '21', ']', '[', '22', ']']
149,000           ['149', ',', '000']
U.S.              ['U', '.', 'S', '.']
(R&D)             ['(', 'R', '&', 'D', ')']
```

</Run>

None of them is split as it should be:

* "_Department's_" should give "_'s_" as one token, because the apostrophe and the "_s_" together mark the possessive.
* "_[26]_", "_[21]_" and "_[22]_" should each stay together, because each one stands for a reference.
* "_149,000_" is one number, and "_U.S._" and "_R&D_" are abbreviations, which should each be one token.

Whether a split is correct can depend on the task. If you want to treat all references alike, for example, splitting "_[26]_" into a bracket, a number and a bracket would be better. Here, we keep each reference as one token because it identifies a specific source.

<Quiz hw="hw2" id="Q1">

**Q1** (0.2 pts): When should a word with a hyphen, such as "_15th-largest_", be split into its parts, and when should it stay one token?

</Quiz>

## Special Cases

To fix these errors, some tokens must be joined again. The function `count_joined()` finds out how many tokens at the beginning of a list belong together:

```python showLineNumbers
def count_joined(tokens: list[str]) -> int:
    match tokens:
        case ["'", 's' | 'S', *_]: return 2
        case ['[', n, ']', *_] if n.isnumeric(): return 3
        case [m, ',', n, *_] if m.isnumeric() and n.isnumeric(): return 3
        case ['U', '.', 'S', '.', *_]: return 4
        case [m, '&', n, *_] if m.isalpha() and n.isalpha(): return 3
        case _: return 1
```

* L1: `tokens` is a list of tokens that are not joined yet. The function returns how many of them, from the first one on, form one token.
* L2: A [`match` statement](https://docs.python.org/3/tutorial/controlflow.html#match-statements) compares the list with the pattern of each `case`, from top to bottom, and uses the first one that fits. In a pattern, `|` means "or", `*_` stands for any remaining tokens, and a name such as `n` stands for any single token. An `if` after the pattern adds a condition.
* L3: The possessive: an apostrophe and "_s_", also in capital letters.
* L4: A reference: a number in brackets.
* L5: A number with a comma, such as "_149,000_".
* L6: The four pieces of "_U.S._".
* L7: Letters joined by "_&_", such as "_R&D_".
* L8: `_` fits anything, so any other token stays on its own.

The function `postprocess()` goes through the tokens of a word, and joins as many of them at a time as `count_joined()` says:

```python showLineNumbers
def postprocess(tokens: list[str]) -> list[str]:
    i, new_tokens = 0, []

    while i < len(tokens):
        n = count_joined(tokens[i:])
        new_tokens.append(''.join(tokens[i:i + n]))
        i += n

    return new_tokens
```

* L1: `tokens` is the list that `delimit()` returns for one word. The function returns a new list, in which the tokens that belong together are joined.
* L5-7: Join the next `n` tokens into one, and move `n` positions further.

<Run>

```python
for word in examples: print(f'{word:<17}', postprocess(delimit(word)))
```

```text
Department's      ['Department', "'s"]
activity"[26]     ['activity', '"', '[26]']
centers.[21][22]  ['centers', '.', '[21]', '[22]']
149,000           ['149,000']
U.S.              ['U.S.']
(R&D)             ['(', 'R&D', ')']
```

</Run>

All six words are now split as we want.

Finally, `tokenize_word()` reads a file, and applies `delimit()` and `postprocess()` to each of its words:

```python showLineNumbers
def tokenize_word(path: str) -> list[str]:
    with open(path) as fin:
        words = fin.read().split()
    return [token for word in words for token in postprocess(delimit(word))]
```

* L1: `path` is the path of a text file. The function returns the tokens of the whole text as a list of strings.
* L4: The tokens of all words are collected in one list.

<Run>

```python
tokens = tokenize_word('dat/emory-wiki.txt')
counts = Counter(tokens)
print(f'{len(tokens)} tokens, {len(counts)} types')
print([token for token in counts if not token.isalpha()])
```

```text
363 tokens, 197 types
[',', '.', '1836', '[18]', '[19]', '[20]', '[21]', '[22]', 'U.S.', "'s", '[23]', '[24]', '[25]', '15th', '-', '[9]', '"', 'R1', ':', '[26]', '[27]', '36th', '(', 'R&D', ')', '[28]', '[29]', '1995', '65', '[5]', '2', '9', '11', '21', '6', '500', '[30]', '149,000', '75', '20', '[31]', '[32]', '[33]']
```

</Run>

* The article has 363 tokens and 197 types. Both numbers are lower than with `delimit()` alone, because the pieces of the special cases are joined again.
* The last line lists every type that contains anything other than letters. All of them are what we want: the references, "_'s_", "_149,000_", "_U.S._" and "_R&D_" are each one token. Together with the words, which contain only letters, the whole article is now split correctly.

However, this takes three functions. [Pattern-based Tokenization](pattern-based-tokenization) does the same with a single pattern.

<Quiz hw="hw2" id="Q2">

**Q2** (0.2 pts): Our tokenizer makes no mistakes on the article. Why is this not enough to call it a good tokenizer, and how would you test it?

</Quiz>

## References

1. Source: [src/word_based_tokenization.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/word_based_tokenization.py).
2. [Emory University](https://en.wikipedia.org/wiki/Emory_University), Wikipedia (as of October 18, 2023), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
3. [Counter](https://docs.python.org/3/library/collections.html#collections.Counter), Python documentation.
4. [Common sequence operations](https://docs.python.org/3/library/stdtypes.html#common-sequence-operations), Python documentation.
5. [string.punctuation](https://docs.python.org/3/library/string.html#string.punctuation), Python documentation.
6. [match statements](https://docs.python.org/3/tutorial/controlflow.html#match-statements), Python documentation.
7. [ELIT Tokenizer](https://github.com/emorynlp/elit-tokenizer), a rule-based tokenizer with many more cases.
