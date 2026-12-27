---
title: Pattern-based Tokenization
status: done
---

# Pattern-based Tokenization

**Pattern-based tokenization** splits a text by describing what a token looks like, such as "one or more digits". In [Word-based Tokenization](word-based-tokenization), splitting the words and joining the special cases again takes three functions. Here, a single pattern does the same job.

## Regular Expressions

A **regular expression** (regex) is a pattern that describes a set of strings. Python supports regular expressions through the [`re`](https://docs.python.org/3/library/re.html) module. To see what each part of a pattern does, the function `find_matches()` prints what several patterns find in the same text:

```python showLineNumbers
import re

def find_matches(text: str, patterns: list[str]):
    print('text:', text)
    for pattern in patterns: print(f'{pattern:<12} {re.findall(pattern, text)}')
```

* L3: `text` is the text to search, and `patterns` is a list of regular expressions. The function prints its results and returns nothing, so it has no `->`.
* L5: `findall()` goes through the text from left to right, and returns a list of all the strings that match the pattern. Anything that does not match is skipped.

We apply it to short texts made up for this section.

### Characters

A letter or a digit in a pattern matches itself, so `cat` finds only "_cat_". The following parts match one character of a certain kind:

<Run>

```python
find_matches('5 cats, 65 dogs', [r'cat', r'[sdmt]', r'[^sdmt]', r'\d', r'\w', r'\s', r'\W', r'[^\w\s]'])
```

```text
text: 5 cats, 65 dogs
cat          ['cat']
[sdmt]       ['t', 's', 'd', 's']
[^sdmt]      ['5', ' ', 'c', 'a', ',', ' ', '6', '5', ' ', 'o', 'g']
\d           ['5', '6', '5']
\w           ['5', 'c', 'a', 't', 's', '6', '5', 'd', 'o', 'g', 's']
\s           [' ', ' ', ' ']
\W           [' ', ',', ' ', ' ']
[^\w\s]      [',']
```

</Run>

* The `r` before a string makes it a [raw string](https://docs.python.org/3/howto/regex.html#the-backslash-plague), in which Python leaves every backslash as it is.
* `[sdmt]` matches one of the characters in the brackets. It does not look for the word "_sdmt_": every match is a single letter, and the order in the brackets makes no difference.
* `[^sdmt]` means the opposite, because of the `^` right after the opening bracket: one character that is not in the brackets.
* `\d` matches a digit, `\w` a letter of any language, a digit or an underscore, and `\s` a whitespace character, such as a space or a line break. "_65_" gives two matches, because each of these parts stands for only one character.
* A capital letter means the opposite: `\W` matches any character that `\w` does not match. `\D` and `\S` work in the same way.
* These parts can also be used in brackets: `[^\w\s]` matches a character that neither `\w` nor `\s` matches, which leaves the punctuation marks and symbols.

Some characters have a special meaning in a pattern, such as the brackets above. A backslash before such a character makes it an ordinary one:

<Run>

```python
find_matches('UTSA, U.S. [5]', [r'U.S.', r'U\.S\.', r'[5]', r'\[5\]'])
```

```text
text: UTSA, U.S. [5]
U.S.         ['UTSA', 'U.S.']
U\.S\.       ['U.S.']
[5]          ['5']
\[5\]        ['[5]']
```

</Run>

* A period matches any character except a line break, so `U.S.` also finds "_UTSA_". With `\.`, only a real period matches.
* `[5]` matches one of the characters in the brackets, which is only "_5_". `\[5\]` includes the brackets.

### Repetition

The symbols `+`, `?` and `*` say how often the character or part right before them can appear. Let us start with `+` and `?`:

<Run>

```python
find_matches('5 cats, 65 dogs, 1 cat', [r'\d', r'\d+', r'cats', r'cats?', r' ?\w+'])
```

```text
text: 5 cats, 65 dogs, 1 cat
\d           ['5', '6', '5', '1']
\d+          ['5', '65', '1']
cats         ['cats']
cats?        ['cats', 'cat']
 ?\w+        ['5', ' cats', ' 65', ' dogs', ' 1', ' cat']
```

</Run>

* `+` means one or more, and takes as many as possible: `\d+` finds "_65_" as one match, not "_6_" and "_5_".
* `?` means zero or one, so what comes before it is optional: `cats?` finds "_cats_" and "_cat_".
* In ` ?\w+`, the optional character is a space. The first match has none, because the text starts with "_5_".

A `*` combines the two: it means zero or more, and also takes as many as possible. Here are all three on the same text:

<Run>

```python
find_matches('h, ha, haaa', [r'ha?', r'ha+', r'ha*'])
```

```text
text: h, ha, haaa
ha?          ['h', 'ha', 'ha']
ha+          ['ha', 'haaa']
ha*          ['h', 'ha', 'haaa']
```

</Run>

* `ha?` allows at most one "_a_", so it finds only the "_ha_" at the beginning of "_haaa_".
* `ha+` needs at least one "_a_", so it does not find the "_h_" alone.
* `ha*` finds all three, with no "_a_", one, or several.

### Alternatives and Groups

A `|` separates alternatives. At each position in the text, they are tried from left to right, and the first one that matches is used:

<Run>

```python
find_matches('R&D', [r'\w+|\w+&\w+', r'\w+&\w+|\w+'])
```

```text
text: R&D
\w+|\w+&\w+  ['R', 'D']
\w+&\w+|\w+  ['R&D']
```

</Run>

The order therefore matters. In the first pattern, `\w+` already matches "_R_", so the second alternative is never used. The longer alternative has to come first.

Parentheses make a **group**, which is treated as one unit. They limit how far a `|` reaches:

<Run>

```python
find_matches("it's, wasn't, we'll", [r"'[st]|ll", r"'(?:[st]|ll)", r"'([st]|ll)"])
```

```text
text: it's, wasn't, we'll
'[st]|ll     ["'s", "'t", 'll']
'(?:[st]|ll) ["'s", "'t", "'ll"]
'([st]|ll)   ['s', 't', 'll']
```

</Run>

* Without a group, the alternatives are `'[st]` and `ll`, so "_ll_" is found without its apostrophe.
* `(?: )` is a **non-capturing group**. It limits the alternatives to `[st]` and `ll`, and the apostrophe comes before both.
* `( )` is a **capturing group**. It finds the same places, but it also captures what is inside the parentheses, and `findall()` then returns only that part. To get the whole match, use `(?: )`.

A `+`, `?` or `*` after a group applies to the whole group:

<Run>

```python
find_matches('haha, ha', [r'ha+', r'(?:ha)+'])
```

```text
text: haha, ha
ha+          ['ha', 'ha', 'ha']
(?:ha)+      ['haha', 'ha']
```

</Run>

`ha+` means an "_h_" followed by one or more "_a_", while `(?:ha)+` means one or more "_ha_".

### Positions

Some parts check a position in the text, but do not add any character to the match:

<Run>

```python
find_matches('this is', [r'is', r'\bis\b'])
find_matches('cats, cat', [r'cat', r'cat(?!s)'])
```

```text
text: this is
is           ['is', 'is']
\bis\b       ['is']
text: cats, cat
cat          ['cat', 'cat']
cat(?!s)     ['cat']
```

</Run>

* `\b` is the edge of a word. `\bis\b` finds only the word "_is_", and not the "_is_" in "_this_".
* `(?! )` is a **negative lookahead**: what is inside it must not come next. `cat(?!s)` finds only the "_cat_" that is not followed by an "_s_".

## Words and Punctuation Marks

The simplest pattern for tokens has only two alternatives, one for words and one for punctuation marks. Let us apply it to [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt):

```python showLineNumbers
with open('dat/emory-wiki.txt') as fin:
    text = fin.read()

pattern_tokens = re.findall(r'\w+|[^\w\s]', text)
```

* L4: `\w+` matches a word or a number, and `[^\w\s]` matches a punctuation mark or a symbol. Nothing matches the spaces, so they are skipped.

<Run>

```python
print(f'{len(pattern_tokens)} tokens')
```

```text
411 tokens
```

</Run>

To see how these tokens differ from those of the word-based tokenizer, the function `diff()` finds the types that appear more often in one of two lists than in the other:

```python showLineNumbers
from collections import Counter

def diff(a: list[str], b: list[str]) -> tuple[list[str], list[str]]:
    a, b = Counter(a), Counter(b)
    return list(a - b), list(b - a)
```

* L3: `a` and `b` are two lists of tokens. The function returns two lists of types: those that appear more often in `a`, and those that appear more often in `b`.
* L5: Subtracting one `Counter` from another keeps only the items with a count above zero, so `a - b` has the types that `a` contains more often than `b`.

<Run>

```python
from src.word_based_tokenization import tokenize_word

word_tokens = tokenize_word('dat/emory-wiki.txt')
more_pattern, more_word = diff(pattern_tokens, word_tokens)
print('more in pattern:', more_pattern)
print('more in word:', more_word)
```

```text
more in pattern: [',', '.', '[', '18', ']', '19', '20', '21', '22', 'U', 'S', "'", 's', '23', '24', '25', '9', '26', '27', 'R', '&', 'D', '28', '29', '5', '30', '149', '000', '31', '32', '33']
more in word: ['[18]', '[19]', '[20]', '[21]', '[22]', 'U.S.', "'s", '[23]', '[24]', '[25]', '[9]', '[26]', '[27]', 'R&D', '[28]', '[29]', '[5]', '[30]', '149,000', '[31]', '[32]', '[33]']
```

</Run>

* The first line imports `tokenize_word()` from the script of Word-based Tokenization, which is a [module](https://docs.python.org/3/tutorial/modules.html) in the src directory.
* The pattern gives as many tokens as `delimit()`, 411, and what still differs are the special cases of Word-based Tokenization: the pattern has more of "_R_", "_&_" and "_D_", for example, and the word tokenizer has "_R&D_". The pattern also has more of "_,_" and "_._", because it splits "_149,000_" and "_U.S._".

## Special Cases

Each special case needs only one more part in the pattern. The function `tokenize_pattern()` splits a text into tokens with all parts together:

```python showLineNumbers
word_pattern = '|'.join([
    r"'[sS]\b",
    r'\[\d+\]',
    r'\d+,\d+',
    r'U\.S\.',
    r'\w+&\w+',
    r'\w+',
    r'[^\w\s]'
])

def tokenize_pattern(text: str) -> list[str]:
    return re.findall(word_pattern, text)
```

* L1: Join the parts with `|`. The first one that matches is used, so the special cases come before the last two parts.
* L2: The possessive "_'s_", also in capital letters. `\b` makes sure that the word ends after the "_s_".
* L3: References such as "_[26]_". The backslashes make the brackets ordinary characters.
* L4-6: "_149,000_", "_U.S._" and "_R&D_".
* L7-8: All other words, numbers and punctuation marks.
* L11: `text` is the text to split. The function returns its tokens as a list of strings.

<Run>

```python
pattern_tokens = tokenize_pattern(text)
more_pattern, more_word = diff(pattern_tokens, word_tokens)
print(f'{len(pattern_tokens)} tokens')
print('more in pattern:', more_pattern)
print('more in word:', more_word)
print('same order:', pattern_tokens == word_tokens)
```

```text
363 tokens
more in pattern: []
more in word: []
same order: True
```

</Run>

There is no difference left: `tokenize_pattern()` gives exactly the same 363 tokens as `tokenize_word()`, in the same order. Seven short parts replace the 21 lines of `delimit()`, `count_joined()` and `postprocess()`.

Regular expressions are also used to find and change information in a text. For example, `re.search()` returns the first match with its position (a [match object](https://docs.python.org/3/library/re.html#match-objects)), and `re.sub()` replaces every match with another string.

:::info
The Python documentation describes the [full syntax](https://docs.python.org/3/library/re.html#regular-expression-syntax), and [regex101](https://regex101.com) lets you try a pattern and explains each part of it.
:::

A pattern describes only what a word looks like, so "_center_" and "_centers_" are still two unrelated tokens, although they are forms of the same word. [Morpheme-based Tokenization](morpheme-based-tokenization) looks inside words to connect them.

<Quiz hw="hw2" id="Q3">

**Q3** (0.2 pts): What kind of information would you extract from a large collection of documents with a regular expression instead of an LLM, and why?

</Quiz>

## References

1. Source: [src/pattern_based_tokenization.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/pattern_based_tokenization.py).
2. [re: Regular expression operations](https://docs.python.org/3/library/re.html), Python documentation.
3. [Regular Expression HOWTO](https://docs.python.org/3/howto/regex.html), Python documentation.
4. [Match objects](https://docs.python.org/3/library/re.html#match-objects), Python documentation.
5. [Modules](https://docs.python.org/3/tutorial/modules.html), Python documentation.
