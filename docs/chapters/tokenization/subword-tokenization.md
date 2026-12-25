---
title: Subword Tokenization
status: in-progress
---

# Subword Tokenization

A **subword** is a piece of a word, which may or may not have a meaning of its own. **Subword tokenization** learns its pieces from a text instead of following rules written by people. The most common method in LLMs is **byte pair encoding** (BPE), which starts from the smallest pieces and repeatedly joins the two that appear together most often.

## Text Chunks

The tokens of `tokenize_pattern()` in Pattern-based Tokenization do not include the spaces. Joining the tokens of [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt) with a space between every two gives almost the original text, but not exactly:

<Run>

```python
from src.pattern_based_tokenization import tokenize_pattern

with open('dat/emory-wiki.txt') as fin:
    text = fin.read()

print(text[:70])
print(' '.join(tokenize_pattern(text)[:12]))
```

```text
Emory University is a private research university in Atlanta, Georgia.
Emory University is a private research university in Atlanta , Georgia .
```

</Run>

The original has no space before the comma and the period, but the tokens do not tell us that. A model that writes text must get every space right, so its tokenizer needs a pattern that keeps the spaces. The function `pre_tokenize()` uses a simplified version of the pattern of [GPT-2](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf), an LLM released by OpenAI in 2019:

```python showLineNumbers
import re

chunk_pattern = '|'.join([
    r"'(?:[sdmt]|ll|ve|re)",
    r' ?[^\W\d_]+',
    r' ?\d+',
    r' ?(?:[^\s\w]|_)+',
    r'\s+(?!\S)',
    r'\s+'
])

def pre_tokenize(text: str) -> list[str]:
    return re.findall(chunk_pattern, text)
```

* L4-9: The pattern has six alternatives, written with the syntax in [Pattern-based Tokenization](pattern-based-tokenization#regular-expressions):

| Alternative | Matches | Example |
|---|---|---|
| `'(?:[sdmt]\|ll\|ve\|re)` | The end of a contraction | "'t" |
| ` ?[^\W\d_]+` | Letters, with an optional space before them | " idea" |
| ` ?\d+` | Digits, with an optional space before them | " 25" |
| ` ?(?:[^\s\w]\|_)+` | Punctuation marks and other symbols, with an optional space before them | "!" |
| `\s+(?!\S)` | Whitespace, except the last one before a word | Three of the four spaces that indent a line of code |
| `\s+` | Any whitespace that is left | A line break before a word |

* L5: `[^\W\d_]` means "not a non-word character, not a digit, and not an underscore", which leaves only letters.
* L8: `(?!\S)` means that the next character must not be a non-whitespace character. `\s+` therefore leaves the last space to the word after it.

The run applies it to a sentence and a piece of code, which are not from the article, and then to the whole article:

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
* In the code, the line break and three of the four spaces are one chunk, and the last space belongs to " return".
* Joining the chunks of the article gives back exactly the original text, so nothing is lost.

This step is called **pre-tokenization**, because its chunks are not the final tokens. BPE splits each chunk further.

:::info
The original pattern of GPT-2 uses `\p{L}` for letters and `\p{N}` for numbers in any language. Python's `re` does not support them, but the separate [regex](https://pypi.org/project/regex/) package does.
:::

## Text as Bytes

A computer stores text as **bytes**, numbers from 0 to 255. In the standard encoding, UTF-8, an English letter takes one byte, and other characters take two to four:

```python showLineNumbers
def to_bytes(chunk: str) -> list[bytes]:
    return [bytes([b]) for b in chunk.encode()]
```

* L2: [`encode()`](https://docs.python.org/3/library/stdtypes.html#str.encode) converts a string into its bytes in UTF-8. Each byte is an integer `b`, and `bytes([b])` turns it into a sequence with that single byte.

<Run>

```python
print(to_bytes('low'))
print(to_bytes('é'))
print(to_bytes('한'))
```

```text
[b'l', b'o', b'w']
[b'\xc3', b'\xa9']
[b'\xed', b'\x95', b'\x9c']
```

</Run>

Python shows a byte as a letter if it stands for one, and as a code such as `\xc3` otherwise. Every text in every language is a sequence of the same 256 possible bytes. If the vocabulary starts with these 256, no text can contain anything unknown.

## Merges

BPE learns from a training text in four steps:

1. Split the text into chunks with `pre_tokenize()`, and each chunk into bytes.
2. Count how often each pair of neighboring tokens appears within the chunks.
3. Join the most frequent pair into a new token everywhere. This is called a **merge**.
4. Repeat steps 2 and 3 until there are as many merges as you want.

```python showLineNumbers
from collections import Counter

def merge(tokens: list[bytes], pair: tuple[bytes, bytes]) -> list[bytes]:
    merged = []
    for token in tokens:
        if merged and (merged[-1], token) == pair: merged[-1] += token
        else: merged.append(token)
    return merged

def train(text: str, n: int) -> list[tuple[bytes, bytes]]:
    counts = Counter(pre_tokenize(text))
    chunks = {chunk: to_bytes(chunk) for chunk in counts}
    merges = []

    for _ in range(n):
        pairs = Counter()
        for chunk, tokens in chunks.items():
            for pair in zip(tokens, tokens[1:]):
                pairs[pair] += counts[chunk]
        if not pairs: break

        best = max(pairs, key=pairs.get)
        merges.append(best)
        chunks = {chunk: merge(tokens, best) for chunk, tokens in chunks.items()}

    return merges
```

* L4-8: Go through the tokens from left to right. If the last token in `merged` and the current one form the `pair`, join them. Otherwise, add the current token to the list.
* L11-12: Count each distinct chunk, and split it into bytes. A chunk that appears many times is processed only once. L12 is a [dictionary comprehension](https://docs.python.org/3/tutorial/datastructures.html#dictionaries), which works like a list comprehension but creates a dictionary.
* L16-19: Count the pairs. [`zip()`](https://docs.python.org/3/library/functions.html#zip) goes through two lists in parallel, here the tokens and the same tokens starting from the second one, which gives every pair of neighbors. Each pair counts as many times as its chunk appears.
* L20: Stop if every chunk is already a single token.
* L22-24: Find the most frequent pair, save it, and apply the merge to all chunks. If several pairs are equally frequent, `max()` takes the one that was counted first.

Let us learn eight merges from seven words:

<Run>

```python
merges = train('low low lower lowest new newer newest', 8)
for a, b in merges: print(a, '+', b, '=', a + b)
```

```text
b'l' + b'o' = b'lo'
b'lo' + b'w' = b'low'
b' ' + b'low' = b' low'
b' ' + b'n' = b' n'
b' n' + b'e' = b' ne'
b' ne' + b'w' = b' new'
b' low' + b'e' = b' lowe'
b's' + b't' = b'st'
```

</Run>

* The pair "_l_" + "_o_" comes first because it appears four times, once in every word that contains "_low_". The next merge can use the result of the previous one, so the pieces grow longer.
* "_low_" and " low" are different tokens, because the space belongs to the chunk.
* " lower" is now split into " lowe" + "r", and " lowest" into " lowe" + "st".

The table follows the word " lower", with its tokens separated by `|`. Merges that change nothing in it are left out:

| After | Tokens of " lower" | Number |
|---|---|---:|
| No merge | ` \| l \| o \| w \| e \| r` | 6 |
| Merge 1 | ` \| lo \| w \| e \| r` | 5 |
| Merge 2 | ` \| low \| e \| r` | 4 |
| Merge 3 | ` low \| e \| r` | 3 |
| Merge 7 | ` lowe \| r` | 2 |

The number of merges is a choice. The vocabulary consists of the 256 bytes plus one token for each merge, so more merges give a larger vocabulary and split a text into fewer tokens.

<Quiz hw="hw2" id="Q5">

**Q5** (0.2 pts): Why does BPE count pairs only within chunks, instead of across the whole text?

</Quiz>

<Quiz hw="hw2" id="Q6">

**Q6** (0.2 pts): How would the learned tokens change if the training text came from one specialized field?

</Quiz>

## New Text

To tokenize a new text, split it into bytes in the same way, and apply the merges in the order in which they were learned:

```python showLineNumbers
def encode(text: str, merges: list[tuple[bytes, bytes]]) -> list[bytes]:
    result = []
    for chunk in pre_tokenize(text):
        tokens = to_bytes(chunk)
        for pair in merges:
            tokens = merge(tokens, pair)
        result.extend(tokens)
    return result

def decode(tokens: list[bytes]) -> str:
    return b''.join(tokens).decode()
```

* L5-6: The order matters, because a later merge may need the result of an earlier one.
* L11: Join the bytes of all tokens and convert them back into a string.

<Run>

```python
print(encode('slower', merges))
print(decode(encode('slower', merges)))
```

```text
[b's', b'low', b'e', b'r']
slower
```

</Run>

The word "_slower_" is not in the training text, but it is not unknown either: it is split into pieces that are in the vocabulary.

## A Longer Text

Seven words are too few to learn anything useful, so let us learn 500 merges from The Chronicles of Narnia, which takes several seconds:

<Run>

```python
with open('dat/chronicles_of_narnia.txt') as fin:
    merges = train(fin.read(), 500)

print([a + b for a, b in merges[:10]])
print(encode('The students brainstormed trailblazing ideas.', merges))
print(encode('학생', merges))
```

```text
[b' t', b'he', b' a', b' s', b' the', b' w', b'in', b' .', b' ,', b'nd']
[b'The', b' st', b'u', b'd', b'ent', b's', b' b', b'ra', b'in', b'st', b'or', b'med', b' t', b'ra', b'il', b'b', b'l', b'a', b'z', b'ing', b' ', b'ide', b'as', b'.']
[b'\xed', b'\x95', b'\x99', b'\xec', b'\x83', b'\x9d']
```

</Run>

* The first merges include the beginnings of many words, such as " t" and " a", punctuation marks after a space, and " the", the most frequent word of the books.
* The sentence is split into 24 tokens, compared with nine in [LLM Foundations](../large_language_models/llm-foundations#text-into-tokens). With only 500 merges, few words are a single token.
* The Korean word "학생" (student) remains six separate bytes because the books contain no Korean, but it can still be encoded and decoded.

Because the merges are in the order learned, the first 100 of them are exactly what training with 100 merges would give. This shows how the number of tokens falls as merges are added:

<Run>

```python
sentence = 'The students brainstormed trailblazing ideas.'
for n in [0, 10, 100, 500]: print(n, len(encode(sentence, merges[:n])))
```

```text
0 45
10 40
100 30
500 24
```

</Run>

The first merges save the most, because they join the most frequent pairs. Each further merge is rarer and helps less, so real tokenizers need tens of thousands of them.

## Morphemes and Subwords

BPE can be seen as a statistical way of looking for morphemes. Instead of reading them from lexica, it learns the pieces that appear often, and many of these are shared by related words. Let us split a few words with the 500 merges:

<Run>

```python
for word in [' walking', ' tallest', ' slowly', ' centers']: print(f'{word:>8} ->', [token.decode() for token in encode(word, merges)])
```

```text
 walking -> [' w', 'alk', 'ing']
 tallest -> [' t', 'all', 'est']
  slowly -> [' sl', 'ow', 'ly']
 centers -> [' c', 'ent', 'ers']
```

</Run>

* "_ing_", "_est_" and "_ly_" are real suffixes, which BPE has found without any list.
* The other pieces are not morphemes in the linguistic sense. In Morpheme-based Tokenization, "_centers_" is "_center_" + "_s_", and both parts have a meaning. Nobody can say what "_ent_" means here.

What a machine finds is therefore different from what a linguist would find, and people cannot easily interpret it. Still, it works well for machines: [learned subwords](https://aclanthology.org/P16-1162/) translated rare words more accurately than word-based methods, and LLMs today rely on learned pieces instead of lexica written by hand. This is a common trade-off in natural language processing: the representation that works best for a machine is often not the one that people can interpret.

## Morphologically Rich Languages

In a **morphologically rich language**, such as Korean, Turkish or Finnish, a word often consists of many morphemes, so one stem appears in many different forms. For example, the Korean word "국가들의" (of nations) is "국가" (nation) + "들" (plural) + "의" (of). Let us learn 300 merges from the [Korean translation](https://github.com/emory-courses/nlp-essentials/blob/main/dat/udhr/korean.txt) of the Universal Declaration of Human Rights, without changing the code:

<Run>

```python
with open('dat/udhr/korean.txt') as fin:
    korean_merges = train(fin.read(), 300)

for word in [' 국가는', ' 국가들의', ' 자유가', ' 자유를', ' 권리와', ' 권리를']: print(word, '->', [token.decode() for token in encode(word, korean_merges)])
```

```text
 국가는 -> [' 국가', '는']
 국가들의 -> [' 국가', '들', '의']
 자유가 -> [' 자유', '가']
 자유를 -> [' 자유를']
 권리와 -> [' 권리와']
 권리를 -> [' 권리를']
```

</Run>

* "국가는" (nation + topic) and "국가들의" are split exactly into their morphemes.
* "자유가" (freedom + subject) is split into its morphemes too, but "자유를" (freedom + object) is a single token, and so are "권리와" (right + and) and "권리를" (right + object). These tokens do not show that they contain "자유" or "권리" (right).

Because of such pieces, many people who worked on these languages were reluctant to use subwords, and preferred tokenizers based on morphological analysis. Experiments on end tasks gave a different picture:

* **Little data:** in translation between English and [Nepali, Sinhala and Kazakh](https://aclanthology.org/2021.eacl-srw.22/), neither morphemes nor BPE was a clear winner.
* **Korean:** in translation learned from [about 800,000 sentence pairs](https://aclanthology.org/2020.aacl-main.17/), BPE was better overall than morphemes, because many morphemes were still unknown words. The best results came from combining the two, by splitting words into morphemes first and applying BPE to them.
* **Turkish:** with language models [pretrained on a large collection of web text](https://arxiv.org/abs/2204.08832), BPE and WordPiece gave the best results, and a morphological tokenizer was only slightly behind.

Tokens that make sense to people are therefore no guarantee of better results. Morphemes can still help BPE, but they need an analyzer for every language. LLMs learn from far more text than any of these studies used, and they rely on learned subwords for all of their languages.

[Tokenization in LLMs](tokenization-in-llms) looks at a tokenizer with far more merges.

<Quiz hw="hw2" id="Q7">

**Q7** (0.2 pts): BPE keeps some forms of a Korean word whole but splits others into a stem and endings. Why can this work well for a model, although it looks inconsistent to a linguist?

</Quiz>

<Quiz hw="hw2" id="Q8">

**Q8** (0.2 pts): When would you prefer tokens that people can interpret, even if other tokens work better for a machine?

</Quiz>

:::info
BPE is not the only method. WordPiece, used by BERT, is similar but chooses its merges by a different score than the frequency of the pair. SentencePiece is a tool that learns subwords from raw text without splitting it into words first, using BPE or another method.
:::

## References

1. Source: [src/subword_tokenization.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/subword_tokenization.py).
2. [str.encode()](https://docs.python.org/3/library/stdtypes.html#str.encode) and [zip()](https://docs.python.org/3/library/functions.html#zip), Python documentation.
3. [Neural Machine Translation of Rare Words with Subword Units](https://aclanthology.org/P16-1162/), Sennrich et al., ACL, 2016.
4. [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf) (GPT-2), Radford et al., 2019.
5. [encoder.py](https://github.com/openai/gpt-2/blob/master/src/encoder.py), the tokenizer of GPT-2, OpenAI.
6. [Google's Neural Machine Translation System](https://arxiv.org/abs/1609.08144) (WordPiece), Wu et al., arXiv, 2016.
7. [SentencePiece: A simple and language independent subword tokenizer and detokenizer for Neural Text Processing](https://aclanthology.org/D18-2012/), Kudo and Richardson, EMNLP, 2018.
8. [The Effectiveness of Morphology-aware Segmentation in Low-Resource Neural Machine Translation](https://aclanthology.org/2021.eacl-srw.22/), Sälevä and Lignos, EACL Student Research Workshop, 2021.
9. [An Empirical Study of Tokenization Strategies for Various Korean NLP Tasks](https://aclanthology.org/2020.aacl-main.17/), Park et al., AACL, 2020.
10. [Impact of Tokenization on Language Models: An Analysis for Turkish](https://arxiv.org/abs/2204.08832), Toraman et al., ACM TALLIP, 22(4), 2023.
