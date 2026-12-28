---
title: Subword Tokenization
status: done
---

# Subword Tokenization

import BpeSteps from '@site/src/components/BpeSteps';

A **subword** is a piece of a word, which may or may not have a meaning of its own. **Subword tokenization** learns its pieces from a text instead of following rules written by people. The most common method in LLMs is **byte pair encoding** (BPE), which starts from the smallest pieces and repeatedly joins the two that appear together most often. It was invented in 1994 [to compress data](https://github.com/emory-courses/nlp-essentials/blob/main/dat/contextual_representations/gage-1994.pdf), and was [adapted to split words](https://aclanthology.org/P16-1162/) in 2016.

## Pre-tokenization

**Pre-tokenization** splits a text into chunks, before BPE splits each chunk into its final tokens. It is needed because BPE joins whatever often stands next to each other: without chunks, it would also join the end of one word with the beginning of the next.

The tokens of `tokenize_pattern()` in [Pattern-based Tokenization](pattern-based-tokenization) cannot serve as chunks, because the original text cannot be recovered from them:

<Run>

```python
from src.pattern_based_tokenization import tokenize_pattern

tokens = tokenize_pattern('Atlanta, Georgia.')
print(tokens)
print(' '.join(tokens))
```

```text
['Atlanta', ',', 'Georgia', '.']
Atlanta , Georgia .
```

</Run>

The original has no space before the comma and the period, but the tokens do not tell us that. A model that writes text must get every space right, so its tokenizer needs a pattern that keeps the spaces. The list `chunk_patterns` has the parts of a simplified version of the pattern of [GPT-2](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf), an LLM released by OpenAI in 2019:

```python showLineNumbers
import re

chunk_patterns = [
    r"'(?:[sdmt]|ll|ve|re)",
    r' ?[^\W\d_]+',
    r' ?\d+',
    r' ?(?:[^\s\w]|_)+',
    r'\s+(?!\S)',
    r'\s+'
]
```

* L4: The end of a contraction, such as "_'t_" or "_'ll_". Unlike `tokenize_pattern()`, this pattern splits "_don't_" into "_don_" and "_'t_", because it always cuts at the apostrophe.
* L5: Letters, with an optional space before them. `[^\W\d_]` means "not a non-word character, not a digit, and not an underscore", which leaves only letters.
* L6: Digits, with an optional space before them.
* L7: All other characters except whitespace, such as punctuation marks, with an optional space before them.
* L8: Whitespace that is not followed by a non-whitespace character. Before a word, `\s+` alone would take all the spaces, but with `(?!\S)` it stops one space earlier and leaves the last one to the word.
* L9: Whitespace that L8 cannot match, such as a single line break before a word.

To see what each alternative adds, let us apply the first one, then the first two, and so on, to a short text with three spaces in a row and a line break:

<Run>

```python
example = "It's 25   cats,\nnot dogs!"
for n in range(1, 7): print(n, re.findall('|'.join(chunk_patterns[:n]), example))
```

```text
1 ["'s"]
2 ['It', "'s", ' cats', 'not', ' dogs']
3 ['It', "'s", ' 25', ' cats', 'not', ' dogs']
4 ['It', "'s", ' 25', ' cats', ',', 'not', ' dogs', '!']
5 ['It', "'s", ' 25', '  ', ' cats', ',', 'not', ' dogs', '!']
6 ['It', "'s", ' 25', '  ', ' cats', ',', '\n', 'not', ' dogs', '!']
```

</Run>

* In rows 2 to 4, a chunk takes one space before it along, such as " cats". The other two spaces before "_cats_" and the line break match nothing, so `findall()` skips them.
* In row 5, the two spaces are a chunk of their own, and " cats" keeps its space, as it would after a single space.
* In row 6, the line break is a chunk too. Now every character is matched by one of the alternatives, so nothing is skipped, and joining the chunks gives back the exact text.

The function `pre_tokenize()` uses all six patterns to split a text into chunks:

```python showLineNumbers
def pre_tokenize(text: str) -> list[str]:
    return re.findall('|'.join(chunk_patterns), text)
```

* L1: `text` is the text to split. The function returns its chunks as a list of strings.

Let us apply it to the whole text of [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt), and check that joining the chunks gives back the original:

<Run>

```python
with open('dat/emory-wiki.txt') as fin:
    text = fin.read()
print(''.join(pre_tokenize(text)) == text)
```

```text
True
```

</Run>

<Quiz hw="hw2" id="Q6">

**Q6** (0.2 pts): Suppose that we split the text only at whitespace, so that each chunk is a word with the space before it. No spaces are lost. How would the tokens that BPE learns differ from those learned with `chunk_patterns`, and why does it matter?

</Quiz>

## Byte Pair Encoding

BPE starts from the smallest pieces of a text, its **bytes**. A computer stores all text as bytes, which are numbers from 0 to 255. In the standard encoding, UTF-8, English letters, digits, spaces and common punctuation marks take one byte each, and most other characters take two to four. The function `to_bytes()` splits a chunk into its bytes:

```python showLineNumbers
def to_bytes(chunk: str) -> list[bytes]:
    return [bytes([b]) for b in chunk.encode()]
```

* L1: `chunk` is one of the strings that `pre_tokenize()` returns. The function returns a list of [`bytes`](https://docs.python.org/3/library/stdtypes.html#bytes-objects) objects, one for each byte of the chunk.
* L2: [`encode()`](https://docs.python.org/3/library/stdtypes.html#str.encode) converts a string into its bytes in UTF-8. Each byte is an integer `b`, and `bytes([b])` turns it into a sequence with that single byte.

<Run>

```python
print(to_bytes(' is'))
print(to_bytes('é'))
print(to_bytes('한'))
```

```text
[b' ', b'i', b's']
[b'\xc3', b'\xa9']
[b'\xed', b'\x95', b'\x9c']
```

</Run>

The Korean character "한" (_han_) takes three bytes. Python shows a byte as a character if it stands for one, and as a code such as `\xc3` otherwise.

BPE learns from a training text in four steps:

1. Split the text into chunks with `pre_tokenize()`, and each chunk into bytes.
2. Count how often each pair of neighboring tokens appears within the chunks.
3. Join the most frequent pair into a new token everywhere. This is called a **merge**.
4. Repeat steps 2 and 3 until there are as many merges as you want.

The animation shows the first ten merges that BPE learns from the article, with the most frequent pairs of the whole article on the left, and six of its words on the right. Use the buttons to go through them:

<BpeSteps />

Every merge changes the counts for the next one. At first, "_n_" and "_i_" are next to each other 33 times. The second merge joins "_i_" with "_t_" wherever it can, which leaves only 26 of these pairs, so "_ni_" has to wait until the tenth merge.

The following code performs steps 1 and 2 for the article:

```python showLineNumbers
from collections import Counter

chunks = pre_tokenize(text)
splits = [to_bytes(chunk) for chunk in chunks]
pairs = Counter(pair for tokens in splits for pair in zip(tokens, tokens[1:]))
```

* L3-4 (step 1): Split the text into chunks, and each chunk into bytes, which are the first tokens.
* L5 (step 2): Count all pairs. The two `for` parts are read from left to right, like nested loops: for the tokens of each chunk, and for each pair in them, take the `pair`.
* L5: `tokens[1:]` is the same list without its first token. [`zip()`](https://docs.python.org/3/library/functions.html#zip) goes through both lists in parallel, so it puts each token together with the next one. For " is", the lists are `[' ', 'i', 's']` and `['i', 's']`, which gives the pairs `(' ', 'i')` and `('i', 's')`.

<Run>

```python
for (a, b), count in pairs.most_common(7): print(f'{(a + b).decode()!r}: {count}')
```

```text
'er': 40
'it': 38
' a': 35
'ni': 33
'es': 33
'th': 31
'te': 29
```

</Run>

* The two bytes of each pair are joined, and `decode()` turns them into text. `!r` prints the [`repr()`](https://docs.python.org/3/library/functions.html#repr) of a value, the way it is written in Python code. For a string, this includes the quotes, which make a space visible.
* The two bytes "_e_" and "_r_" are next to each other 40 times, more often than any other pair, so "_er_" becomes the first merge.

The function `merge()` does step 3 for one chunk:

```python showLineNumbers
def merge(tokens: list[bytes], pair: tuple[bytes, bytes]) -> list[bytes]:
    merged = []
    for token in tokens:
        if merged and (merged[-1], token) == pair: merged[-1] += token
        else: merged.append(token)
    return merged
```

* L1: `tokens` is a chunk as a list of tokens, and `pair` has the two tokens to join. The function returns the new list of tokens.
* L3-5: Go through the tokens from left to right. If the last token in `merged` and the current one form the `pair`, join them; otherwise, add the current token to the list. For example, the pair `('e', 'r')` turns `[' ', 'S', 'p', 'e', 'a', 'k', 'e', 'r']` into `[' ', 'S', 'p', 'e', 'a', 'k', 'er']`.

The function `train()` performs all the steps:

```python showLineNumbers
def train(chunks: list[str], n: int) -> list[tuple[bytes, bytes]]:
    counts = Counter(chunks)
    splits = {chunk: to_bytes(chunk) for chunk in counts}
    merges = []

    for _ in range(n):
        pairs = Counter()
        for chunk, tokens in splits.items():
            for pair in zip(tokens, tokens[1:]):
                pairs[pair] += counts[chunk]
        if not pairs: break

        best = max(pairs, key=pairs.get)
        merges.append(best)
        splits = {chunk: merge(tokens, best) for chunk, tokens in splits.items()}

    return merges
```

* L1: `chunks` is the list of chunks of the training text, and `n` is the number of merges to learn. The function returns the merges in the order in which they are learned, each as a pair of the two tokens to join.
* L2-3 (step 1): Count each distinct chunk, and split it into bytes. A chunk that appears many times is processed only once. L3 is a [dictionary comprehension](https://docs.python.org/3/tutorial/datastructures.html#dictionaries), which works like a list comprehension but creates a dictionary.
* L6 (step 4): Repeat steps 2 and 3 for each of the `n` merges.
* L7-10 (step 2): Count the pairs. Each pair counts as many times as its chunk appears.
* L11: Stop if every chunk is already a single token.
* L13-15 (step 3): Find the most frequent pair, save it, and apply the merge to all chunks. `max()` takes the first of several equally frequent pairs.

Let us learn 100 merges from the article, and print the first ten of them and the ten longest pieces:

<Run>

```python
merges = train(chunks, 100)
for a, b in merges[:10]: print(f'{a.decode()!r} + {b.decode()!r} = {(a + b).decode()!r}')

learned = [(a + b).decode() for a, b in merges]
print('\nlongest:', sorted(learned, key=len, reverse=True)[:10])
```

```text
'e' + 'r' = 'er'
'i' + 't' = 'it'
' ' + 'a' = ' a'
'e' + 's' = 'es'
't' + 'h' = 'th'
'i' + 'n' = 'in'
'o' + 'r' = 'or'
'er' + 's' = 'ers'
'a' + 't' = 'at'
'n' + 'i' = 'ni'

longest: [' University', ' university', 'niversity', ' research', ' National', 'niversit', ' United', ' States', 'ational', 'nivers']
```

</Run>

* The first merges are short pieces that appear in many words, such as "_er_" and "_it_". The eighth joins "_er_", the result of the first, with "_s_". In this way, the pieces grow longer.
* " a" begins with a space, because the space belongs to the chunk.
* `sorted()` with `key=len` and `reverse=True` puts the longest pieces first. They include whole words that appear often in the article, such as " University" and " research", and the steps that lead to them, such as "_nivers_" and "_niversit_".

The number of merges is a choice. The vocabulary consists of the 256 bytes plus one token for each merge, so more merges give a larger vocabulary and split a text into fewer tokens. The article is too short for many more merges: after 222 of them, no pair in it appears more than once, so BPE would only memorize the article. Real tokenizers learn tens or hundreds of thousands of merges from far more text.

:::info
BPE is not the only way to learn subwords. WordPiece, used by BERT, does not simply join the most frequent pair, but chooses its merges by a different score. SentencePiece is a tool that learns subwords with BPE or another method, directly from raw text, without pre-tokenization.
:::

<Quiz hw="hw2" id="Q7">

**Q7** (0.2 pts): For English text, BPE would learn almost the same tokens if it started from characters instead of bytes. What is the advantage of starting from bytes, and what does it cost?

</Quiz>

## BPE Tokenizer

A new text is split into bytes in the same way, and the merges are applied in the order in which they were learned. Let us apply them to " researcher", which is not in the article, and print every merge that changes it:

<Run>

```python
tokens = to_bytes(' researcher')
print('bytes:   ', [token.decode() for token in tokens])
for i, pair in enumerate(merges, 1):
    merged = merge(tokens, pair)
    if merged != tokens: print(f'merge {i:>2}:', [token.decode() for token in merged])
    tokens = merged
```

```text
bytes:    [' ', 'r', 'e', 's', 'e', 'a', 'r', 'c', 'h', 'e', 'r']
merge  1: [' ', 'r', 'e', 's', 'e', 'a', 'r', 'c', 'h', 'er']
merge  4: [' ', 'r', 'es', 'e', 'a', 'r', 'c', 'h', 'er']
merge 12: [' ', 'r', 'es', 'ea', 'r', 'c', 'h', 'er']
merge 40: [' ', 'res', 'ea', 'r', 'c', 'h', 'er']
merge 41: [' ', 'res', 'ea', 'r', 'ch', 'er']
merge 44: [' ', 'res', 'ea', 'rch', 'er']
merge 53: [' ', 'res', 'earch', 'er']
merge 68: [' res', 'earch', 'er']
merge 69: [' research', 'er']
```

</Run>

BPE has never seen "_researcher_", but it is not an unknown word: it is split into " research" and "_er_", which are both in the vocabulary.

The function `tokenize_bpe()` does this for every chunk of a text:

```python showLineNumbers
def tokenize_bpe(merges: list[tuple[bytes, bytes]], text: str) -> list[bytes]:
    result = []
    for chunk in pre_tokenize(text):
        tokens = to_bytes(chunk)
        for pair in merges:
            tokens = merge(tokens, pair)
        result.extend(tokens)
    return result
```

* L1: `merges` is the list that `train()` returns, and `text` is the text to tokenize. The function returns the tokens of all chunks in one list.
* L5-6: The order matters, because a later merge may need the result of an earlier one.

<Run>

```python
tokens = tokenize_bpe(merges, 'Emory is researching health in the United States.')
print([token.decode() for token in tokens])
```

```text
['Emory', ' is', ' research', 'ing', ' h', 'ealth', ' in', ' the', ' United', ' States', '.']
```

</Run>

* " researching" is not in the article, but it is split into " research" and the suffix "_ing_", which are both useful pieces.
* " health" is not a chunk of the article either, which has only " Health" and " healthcare". It is split into " h" and "_ealth_", because BPE joins what is frequent, not what has a meaning.
* All the other words are single tokens.

The function `decode()` turns the tokens back into text:

```python showLineNumbers
def decode(tokens: list[bytes]) -> str:
    return b''.join(tokens).decode()
```

* L1-2: `tokens` is a list that `tokenize_bpe()` returns. The function joins the bytes of all tokens, and returns them as a string.

<Run>

```python
print(decode(tokens))
```

```text
Emory is researching health in the United States.
```

</Run>

<Quiz hw="hw2" id="Q8">

**Q8** (0.2 pts): Suppose that `pre_tokenize()` returned the following chunks for the cats and dogs example in [Pre-tokenization](#pre-tokenization):

```text
['It', "'s", ' ', '25', '   ', 'cats', ',', '\n', 'not', ' ', 'dogs', '!']
```

Would they be better for BPE than the chunks in row 6? Why or why not?

</Quiz>

## Morphemes vs. Subwords

[Morpheme-based Tokenization](morpheme-based-tokenization) splits a word into the pieces listed in lexica, which people have to write. BPE learns its pieces from how often they appear in a text, without knowing what they mean. Let us compare how the two methods split a few words of the article:

<Run>

```python
from src.morpheme_based_tokenization import analyze, get_lexica, tokenize_morph

lexica = get_lexica()
print(f"{'word':<13} {'morphemes':<19} subwords")
for word in ['leading', 'founded', 'centers', 'universities', 'national', 'international']:
    print(f"{word:<13} {str(analyze(lexica, word)):<19} {[token.decode() for token in tokenize_bpe(merges, ' ' + word)]}")
```

```text
word          morphemes           subwords
leading       ['lead', 'ing']     [' l', 'ead', 'ing']
founded       ['found', 'ed']     [' f', 'ou', 'nd', 'ed']
centers       ['center', 's']     [' c', 'ent', 'ers']
universities  ['university', 's'] [' u', 'niversit', 'i', 'es']
national      ['national']        [' ', 'n', 'ational']
international ['international']   [' in', 't', 'er', 'n', 'ational']
```

</Run>

* "_ing_" and "_ed_" are real suffixes, which BPE has found without any list.
* Other pieces are not morphemes. "_centers_" ends in "_ers_" instead of "_s_", and "_ational_" is shared by "_national_" and "_international_", but it cuts the stem "_nation_". Each part of "_center_" + "_s_" has a meaning, while a piece such as "_c_" means nothing.

The following run compares the numbers of tokens and types in the whole article:

<Run>

```python
morphs = tokenize_morph(lexica, text)
subwords = tokenize_bpe(merges, text)

for name, tokens in [('morphemes', morphs), ('subwords', subwords)]:
    print(f'{name:>9}: {len(tokens):>4} tokens, {len(set(tokens))} types')
```

```text
morphemes:  436 tokens, 186 types
 subwords: 1073 tokens, 153 types
```

</Run>

* BPE gives more than twice as many tokens, because with only 100 merges, most words are still split into several short pieces. It has fewer types only because the vocabulary is still small: the article has 70 different characters, so 100 merges give at most 170 types.
* The lexica are customized for this article, and the merges are learned from it, so these numbers do not show how well either method works on other texts.

What a machine finds is different from what a linguist would find, and people cannot easily interpret it. Still, it works well for machines: [learned subwords](https://aclanthology.org/P16-1162/) translated rare words more accurately than word-based methods, and LLMs rely on learned pieces instead of lexica written by hand. This is a common trade-off in natural language processing: the representation that works best for a machine is often not the one that people can interpret.

With more merges, the pieces become longer, and a text is split into fewer tokens. [Tokenization in LLMs](tokenization-in-llms) looks at a tokenizer with a vocabulary of about 200,000 tokens, and at what its pieces mean for the use of a model.

## References

1. Source: [src/subword_tokenization.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/subword_tokenization.py).
2. [Bytes objects](https://docs.python.org/3/library/stdtypes.html#bytes-objects), [str.encode()](https://docs.python.org/3/library/stdtypes.html#str.encode), [dictionary comprehensions](https://docs.python.org/3/tutorial/datastructures.html#dictionaries), [zip()](https://docs.python.org/3/library/functions.html#zip) and [repr()](https://docs.python.org/3/library/functions.html#repr), Python documentation.
3. [A New Algorithm for Data Compression](https://github.com/emory-courses/nlp-essentials/blob/main/dat/contextual_representations/gage-1994.pdf), Gage, The C Users Journal, 1994.
4. [Neural Machine Translation of Rare Words with Subword Units](https://aclanthology.org/P16-1162/), Sennrich et al., ACL, 2016.
5. [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf) (GPT-2), Radford et al., 2019.
6. [encoder.py](https://github.com/openai/gpt-2/blob/master/src/encoder.py), the tokenizer of GPT-2, OpenAI.
7. [Google's Neural Machine Translation System](https://arxiv.org/abs/1609.08144) (WordPiece), Wu et al., arXiv, 2016.
8. [SentencePiece: A simple and language independent subword tokenizer and detokenizer for Neural Text Processing](https://aclanthology.org/D18-2012/), Kudo and Richardson, EMNLP, 2018.
