---
title: Pattern-based Tokenization
status: in-progress
---

# Pattern-based Tokenization

**Pattern-based tokenization** splits a text by describing what a token looks like, such as "one or more digits". In [Word-based Tokenization](word-based-tokenization), splitting the words and joining the special cases again takes three functions. Here, a single pattern does the same job.

## Regular Expressions

A **regular expression** (regex) is a pattern that describes a set of strings. Python supports regular expressions through the [`re`](https://docs.python.org/3/library/re.html) module, whose function `findall()` returns all parts of a text that match a pattern, from left to right. The function `find_missing()` compares the result with the correct tokens, and returns the types that the pattern does not find as often as it should:

```python showLineNumbers
import re
from collections import Counter

def find_missing(tokens: list[str], correct: list[str]) -> list[str]:
    return list(Counter(correct) - Counter(tokens))
```

* L5: Subtracting one `Counter` from another keeps only the items with a count above zero.

Let us try two patterns on the Emory article, where the correct tokens come from `tokenize_word()`:

<Run>

```python
with open('dat/emory-wiki.txt') as fin:
    text = fin.read()
correct = tokenize_word('dat/emory-wiki.txt', delims)

for pattern in [r'\w+', r'\w+|[^\w\s]']:
    tokens = re.findall(pattern, text)
    print(f'{pattern}: {len(tokens)} tokens')
    print(find_missing(tokens, correct), end='\n\n')
```

```text
\w+: 329 tokens
[',', '.', '[18]', '[19]', '[20]', '[21]', '[22]', 'U.S.', "'s", '[23]', '[24]', '[25]', '-', '[9]', '"', ':', '[26]', '[27]', '(', 'R&D', ')', '[28]', '[29]', '[5]', '[30]', '149,000', '[31]', '[32]', '[33]']

\w+|[^\w\s]: 411 tokens
['[18]', '[19]', '[20]', '[21]', '[22]', 'U.S.', "'s", '[23]', '[24]', '[25]', '[9]', '[26]', '[27]', 'R&D', '[28]', '[29]', '[5]', '[30]', '149,000', '[31]', '[32]', '[33]']

```

</Run>

* The `r` before a string makes it a [raw string](https://docs.python.org/3/howto/regex.html#the-backslash-plague), in which Python leaves every backslash as it is.
* `\w+` finds words and numbers, but no punctuation marks.
* `\w+|[^\w\s]` also finds every punctuation mark. What is still missing are the special cases of Word-based Tokenization, and "_R&D_".

The patterns on this page are built from these parts:

| Syntax | Matches | Example |
|---|---|---|
| `[ ]` | One of the characters in the brackets | `[sdmt]` matches "s" |
| `[^ ]` | One character that is not in the brackets | `[^\w\s]` matches "," |
| `\d` | A digit | `\d\d` matches "25" |
| `\w` | A letter, a digit or an underscore, in any language | `\w` matches "a", "é" and "한" |
| `\s` | A whitespace character, such as a space or a line break | `\d\s` matches "5 " |
| `\b` | The edge of a word | `\bis\b` matches "is", but not the "is" in "this" |
| `\.` | A period, because a period alone matches any character except a line break | `U\.S\.` matches "U.S." |
| `+` | One or more of what comes before it | `\d+` matches "7" and "2027" |
| `?` | Zero or one of what comes before it | `votes?` matches "vote" and "votes" |
| `\|` | Either the left or the right side | `cat\|dog` matches "cat" and "dog" |
| `(?: )` | A group, treated as one unit | `(?:ha)+` matches "ha" and "hahaha" |

## Special Cases

Each special case needs only one more part in the pattern:

```python showLineNumbers
parts = [
    r"'s\b",
    r'\[\d+\]',
    r'\d+,\d+',
    r'U\.S\.',
    r'\w+&\w+',
    r'\w+',
    r'[^\w\s]'
]
word_pattern = '|'.join(parts)
```

* L2: The possessive "_'s_". `\b` makes sure that the word ends after the "_s_".
* L3: References such as "_[26]_". The backslashes make the brackets ordinary characters.
* L4-6: "_149,000_", "_U.S._" and "_R&D_".
* L7-8: All other words, numbers and punctuation marks.
* L10: Join the parts with `|`. At each position, the first part that matches is used, so the special cases come before `\w+`.

The run starts with the last two parts, and adds the others one at a time:

<Run>

```python
for i in reversed(range(6)):
    tokens = re.findall('|'.join(parts[i:]), text)
    print(f'{parts[i]:>8}: {len(tokens)} tokens, missing types: {len(find_missing(tokens, correct))}')
print()

tokens = re.findall(word_pattern, text)
print(tokens == correct)
```

```text
     \w+: 411 tokens, missing types: 22
 \w+&\w+: 409 tokens, missing types: 21
  U\.S\.: 403 tokens, missing types: 20
 \d+,\d+: 401 tokens, missing types: 19
 \[\d+\]: 365 tokens, missing types: 1
    's\b: 363 tokens, missing types: 0

True
```

</Run>

* Every part fixes one kind of error, until nothing is missing.
* The last line compares the tokens of `word_pattern` with the correct ones: they are exactly the same 363 tokens as `tokenize_word()`, in the same order. Seven short parts replace the 20 lines of `delimit()`, `count_joined()` and `postprocess()`.

Regular expressions are also used to find and change information in a text. For example, `re.search()` returns the first match with its position (a [match object](https://docs.python.org/3/library/re.html#match-objects)), and `re.sub()` replaces every match with another string. The Python documentation describes the [full syntax](https://docs.python.org/3/library/re.html#regular-expression-syntax), and [regex101](https://regex101.com) lets you try a pattern and explains each part of it.

<Quiz hw="hw2" id="Q3">

**Q3** (0.2 pts): An LLM can also find information in a text. When would you choose a regular expression instead?

</Quiz>

## Text Chunks

Our tokens have lost the spaces, so the text cannot be put back together:

<Run>

```python
print(text[:62])
print(''.join(tokens)[:54])
```

```text
Emory University is a private research university in Atlanta, 
EmoryUniversityisaprivateresearchuniversityinAtlanta,G
```

</Run>

A model that writes text must also produce the spaces, so its tokenizer needs a pattern that keeps everything. The function `pre_tokenize()` uses a simplified version of the pattern of GPT-2:

```python showLineNumbers
pattern = r"'(?:[sdmt]|ll|ve|re)| ?[^\W\d_]+| ?\d+| ?(?:[^\s\w]|_)+|\s+(?!\S)|\s+"

def pre_tokenize(text: str) -> list[str]:
    return re.findall(pattern, text)
```

* L1: The pattern has six alternatives, separated by `|`. At each position, the first alternative that matches is used:

| Alternative | Matches | Example |
|---|---|---|
| `'(?:[sdmt]\|ll\|ve\|re)` | The end of a contraction | "'t" |
| ` ?[^\W\d_]+` | Letters, with an optional space before them | " idea" |
| ` ?\d+` | Digits, with an optional space before them | " 25" |
| ` ?(?:[^\s\w]\|_)+` | Punctuation marks and other symbols, with an optional space before them | "!" |
| `\s+(?!\S)` | Whitespace, except the last one before a word | Three of the four spaces that indent a line of code |
| `\s+` | Any whitespace that is left | A line break before a word |

* `[^\W\d_]` means "not a non-word character, not a digit, and not an underscore", which leaves only letters.
* `(?!\S)` is a _negative lookahead_: it checks that the next character is not a non-whitespace character, without making it part of the match.

<Run>

```python
sentence = "The students' idea wasn't bad: 25 votes!"
print(pre_tokenize(sentence))
print(pre_tokenize('def f(x):\n    return x'))
print(''.join(pre_tokenize(text)) == text)
```

```text
['The', ' students', "'", ' idea', ' wasn', "'t", ' bad', ':', ' 25', ' votes', '!']
['def', ' f', '(', 'x', '):', '\n   ', ' return', ' x']
True
```

</Run>

* A space belongs to the beginning of the chunk after it: " students" is one chunk, not a space and a word.
* Joining the chunks of the article gives back exactly the original text, so nothing is lost.

This step is called **pre-tokenization**, because its chunks are not the final tokens. [Subword Tokenization](subword-tokenization) will split each chunk further, but never join two chunks into one token.

:::info
The original pattern of GPT-2 uses `\p{L}` for letters and `\p{N}` for numbers in any language. Python's `re` does not support them, but the separate [regex](https://pypi.org/project/regex/) package does.
:::

Both patterns describe only what a word looks like, so "_center_" and "_centers_" are still two unrelated tokens, although they are forms of the same word. [Morpheme-based Tokenization](morpheme-based-tokenization) looks inside words to connect them.

## References

1. Source: [src/pattern_based_tokenization.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/pattern_based_tokenization.py).
2. [re: Regular expression operations](https://docs.python.org/3/library/re.html), Python documentation.
3. [Regular Expression HOWTO](https://docs.python.org/3/howto/regex.html), Python documentation.
4. [Match objects](https://docs.python.org/3/library/re.html#match-objects), Python documentation.
5. [encoder.py](https://github.com/openai/gpt-2/blob/master/src/encoder.py), the tokenizer of GPT-2, OpenAI.
