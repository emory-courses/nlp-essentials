---
title: Subword Tokenization
status: in-progress
---

# Subword Tokenization

A **subword** is a piece of a word, which may or may not have a meaning of its own. **Subword tokenization** learns its pieces from a text instead of following rules written by people. The most common method in LLMs is **byte pair encoding** (BPE), which starts from the smallest pieces and repeatedly joins the two that appear together most often.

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

1. Split the text into chunks with the pattern in [Pattern-based Tokenization](pattern-based-tokenization#text-chunks), and each chunk into bytes.
2. Count how often each pair of neighboring tokens appears within the chunks.
3. Join the most frequent pair into a new token everywhere. This is called a **merge**.
4. Repeat steps 2 and 3 until there are as many merges as you want.

```python showLineNumbers
from collections import Counter

def merge(tokens: list[bytes], pair: tuple[bytes, bytes]) -> list[bytes]:
    merged, i = [], 0
    while i < len(tokens):
        if tuple(tokens[i:i + 2]) == pair:
            merged.append(tokens[i] + tokens[i + 1])
            i += 2
        else:
            merged.append(tokens[i])
            i += 1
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

* L3-12: Join every occurrence of `pair` in a list of tokens, going from left to right.
* L15-16: Count each distinct chunk, and split it into bytes. A chunk that appears many times is processed only once. L16 is a [dictionary comprehension](https://docs.python.org/3/tutorial/datastructures.html#dictionaries), which works like a list comprehension but creates a dictionary.
* L20-23: Count the pairs. [`zip()`](https://docs.python.org/3/library/functions.html#zip) goes through two lists in parallel, here the tokens and the same tokens starting from the second one, which gives every pair of neighbors. Each pair counts as many times as its chunk appears.
* L24: Stop if every chunk is already a single token.
* L26-28: Find the most frequent pair, save it, and apply the merge to all chunks. If several pairs are equally frequent, `max()` takes the one that was counted first.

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

<Quiz hw="hw2" id="Q6">

**Q6** (0.2 pts): Why does BPE count pairs only within chunks, instead of across the whole text?

</Quiz>

<Quiz hw="hw2" id="Q7">

**Q7** (0.2 pts): How would the learned tokens change if the training text came from one specialized field?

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

[Tokenization in LLMs](tokenization-in-llms) looks at a tokenizer with far more merges.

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
5. [Google's Neural Machine Translation System](https://arxiv.org/abs/1609.08144) (WordPiece), Wu et al., arXiv, 2016.
6. [SentencePiece: A simple and language independent subword tokenizer and detokenizer for Neural Text Processing](https://aclanthology.org/D18-2012/), Kudo and Richardson, EMNLP, 2018.
