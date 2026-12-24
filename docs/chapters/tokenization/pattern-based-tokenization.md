---
title: Pattern-based Tokenization
status: in-progress
---

# Pattern-based Tokenization

**Pattern-based tokenization** splits a text by describing what a token looks like, such as "one or more digits", instead of listing the tokens. It needs no dictionary, so a single pattern can split any text into words, numbers and punctuation marks. The tokenizers of many LLMs use such a pattern as their first step.

## Regular Expressions

A **regular expression** (regex) is a pattern that describes a set of strings. Python supports regular expressions through the [`re`](https://docs.python.org/3/library/re.html) module. Its function `findall()` returns all parts of a text that match a pattern, from left to right:

<Run>

```python
import re

text = "The students' idea wasn't bad: 25 votes!"
print(re.findall(r'[aeiou]', text))
print(re.findall(r'\d+', text))
print(re.findall(r'\w+', text))
print(re.findall(r'\w+|[^\w\s]', text))
```

```text
['e', 'u', 'e', 'i', 'e', 'a', 'a', 'a', 'o', 'e']
['25']
['The', 'students', 'idea', 'wasn', 't', 'bad', '25', 'votes']
['The', 'students', "'", 'idea', 'wasn', "'", 't', 'bad', ':', '25', 'votes', '!']
```

</Run>

The `r` before a string makes it a [raw string](https://docs.python.org/3/howto/regex.html#the-backslash-plague), in which Python leaves every backslash as it is. The four patterns match vowels, numbers, words, and words or punctuation marks. They are built from these parts:

| Syntax | Matches | Example |
|---|---|---|
| `[ ]` | One of the characters in the brackets | `[aeiou]` matches a vowel |
| `[^ ]` | One character that is not in the brackets | `[^aeiou]` matches anything but a vowel |
| `\d` | A digit | `\d\d` matches "25" |
| `\w` | A letter, a digit or an underscore, in any language | `\w` matches "a", "é" and "한" |
| `\s` | A whitespace character, such as a space or a line break | `\d\s` matches "5 " |
| `+` | One or more of what comes before it | `\d+` matches "7" and "2027" |
| `?` | Zero or one of what comes before it | `votes?` matches "vote" and "votes" |
| `{m,n}` | Between `m` and `n` of what comes before it | `\d{2,4}` matches "25" and "2027" |
| `\b` | The edge of a word | `\bis\b` matches "is", but not the "is" in "this" |
| `\|` | Either the left or the right side | `cat\|dog` matches "cat" and "dog" |
| `(?: )` | A group, treated as one unit | `(?:ha)+` matches "ha" and "hahaha" |

The capital letters `\D`, `\W` and `\S` match the opposite of `\d`, `\w` and `\s`. The Python documentation describes the [full syntax](https://docs.python.org/3/library/re.html#regular-expression-syntax), and [regex101](https://regex101.com) lets you try a pattern and explains each part of it.

## Matches and Groups

`findall()` returns only strings. Other functions return a [match object](https://docs.python.org/3/library/re.html#match-objects), which also knows where the match is, or change the text:

```python showLineNumbers
title = re.compile(r'M[rs]\.')
```

* L1: `compile()` turns a pattern into an object that can be used many times. The backslash in `\.` makes it a period, because a period alone matches any character except a line break.

<Run>

```python
sentence = 'Here are Mr. and Ms. Wayne.'
print(title.match(sentence))
print(title.search(sentence))
for m in title.finditer(sentence): print(m.group(), m.start(), m.end())
print(title.sub('Dr.', sentence))
```

```text
None
<re.Match object; span=(9, 12), match='Mr.'>
Mr. 9 12
Ms. 17 20
Here are Dr. and Dr. Wayne.
```

</Run>

* `match()` looks only at the beginning of the text, where there is no title, so it returns `None`.
* `search()` returns the first match anywhere in the text.
* `finditer()` goes through all matches, here with the start and end positions of each.
* `sub()` replaces every match with another string.

Parentheses without `?:` make a **capturing group**, whose part of the match can be read separately. The following pattern splits an email address into the name and the domain:

```python showLineNumbers
email = re.compile(r'([\w.]+)@(\w+(?:\.\w+)+)')
```

* L1: The first group is the part before the `@`: letters, digits, underscores and periods. The second is a word followed by one or more parts that start with a period.

<Run>

```python
m = email.search('Send your question to jane.doe@cs.emory.edu, please.')
print(m.group())
print(m.group(1), m.group(2))
print(email.findall('a@emory.edu and b@gatech.edu'))
```

```text
jane.doe@cs.emory.edu
jane.doe cs.emory.edu
[('a', 'emory.edu'), ('b', 'gatech.edu')]
```

</Run>

`group()` is the whole match, and `group(1)` and `group(2)` are the two groups. If a pattern has capturing groups, `findall()` returns the groups instead of the whole matches, which is a common source of confusion. The pattern in the next section therefore uses only `(?: )`.

The email pattern is a simplification: real addresses can also contain characters such as `-` and `+`. Test a pattern on real examples before you rely on it.

<Quiz hw="hw2" id="Q5">

**Q5** (0.2 pts): An LLM can also find information in a text. When would you choose a regular expression instead?

</Quiz>

## Text Chunks

A tokenizer can be a single call of `findall()`. The pattern `\w+|[^\w\s]` at the beginning of this page already splits a text into words and punctuation marks, but it loses the spaces, so the original text cannot be put back together from its output. A model that writes text must also produce the spaces, so its tokenizer needs a pattern that keeps everything. The following is a simplified version of the pattern of GPT-2:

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
print(pre_tokenize(text))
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
* Joining the chunks gives back exactly the original text, so nothing is lost.

This step is called **pre-tokenization**, because its chunks are not the final tokens. The next page, [Subword Tokenization](subword-tokenization), splits each chunk further, but never joins two chunks into one token.

:::info
The original pattern of GPT-2 uses `\p{L}` for letters and `\p{N}` for numbers in any language. Python's `re` does not support them, but the separate [regex](https://pypi.org/project/regex/) package does.
:::

## References

1. Source: [src/pattern_based_tokenization.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/pattern_based_tokenization.py).
2. [re: Regular expression operations](https://docs.python.org/3/library/re.html), Python documentation.
3. [Regular Expression HOWTO](https://docs.python.org/3/howto/regex.html), Python documentation.
4. [Match objects](https://docs.python.org/3/library/re.html#match-objects), Python documentation.
5. [encoder.py](https://github.com/openai/gpt-2/blob/master/src/encoder.py), the tokenizer of GPT-2, OpenAI.
