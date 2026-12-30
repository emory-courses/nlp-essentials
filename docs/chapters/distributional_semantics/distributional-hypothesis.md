---
title: Distributional Hypothesis
status: done
---

# Distributional Hypothesis

The [**distributional hypothesis**](https://doi.org/10.1080/00437956.1954.11659520) says that words that appear in similar contexts tend to have similar meanings. The **context** of a word is the text around it, such as the two words before it and the two words after it.

Consider two sentences with a blank:

> A: I sat on a \_\_.
>
> B: I played with my \_\_.

Words such as "_bench_", "_chair_" and "_sofa_" fit into A, and all of them are things to sit on. Words such as "_child_", "_dog_" and "_friend_" fit into B, and all of them are someone to play with. We know this about a word that fits even if we have never seen it before, because the context tells us.

## Text as Vectors

As in [LLM Foundations](../large_language_models/llm-foundations#text-into-vectors), words and texts have to become vectors, which are lists of numbers. The simplest vectors have one position for each word of a vocabulary. The function `vocabulary()` decides which words get a position:

```python showLineNumbers
from collections import Counter

def vocabulary(documents: list[list[str]], least: int) -> dict[str, int]:
    counts = Counter(word for words in documents for word in words)
    kept = sorted(word for word, count in counts.items() if count >= least)
    return {word: i for i, word in enumerate(kept)}
```

* L3: `documents` is a list of texts, each as a list of words, and `least` is how often a word must appear to be kept. The function returns the position of each word, such as `{'a': 0, 'and': 1}`.
* L5: A rare word is left out, because a few examples say little about its meaning.

We use the first six [Oz books](https://github.com/emory-courses/nlp-essentials/tree/main/dat/oz), and keep the words that appear at least five times. All words are in lowercase, so that "_Road_" and "_road_" share one position:

<Run>

```python
from src.ngram_models import BOOKS, read_paragraphs

paragraphs = [[word.lower() for word in words] for words in read_paragraphs(BOOKS[:6])]
vocab = vocabulary(paragraphs, 5)
print(f'paragraphs: {len(paragraphs):,}, words in the vocabulary: {len(vocab):,}')
```

```text
paragraphs: 8,499, words in the vocabulary: 3,606
```

</Run>

A **bag of words** says how often each word of the vocabulary appears in a text, but not in which order. A paragraph has only a few of the 3,606 words, so almost all numbers of its vector are 0. Such a vector is called **sparse**. It is usually written in **sparse notation**, which lists only the positions that are not 0, together with their numbers. The function `bag_of_words()` returns this notation:

```python showLineNumbers
def bag_of_words(words: list[str], vocab: dict[str, int]) -> Counter[int]:
    return Counter(vocab[word] for word in words if word in vocab)
```

* L1: `words` are the words of a text, and `vocab` is the result of `vocabulary()`. The function returns the count of each position that is not 0. A `Counter` gives 0 for all others, without storing them.

Two other vectors describe a single word, and both can be made with the same function:

* A **one-hot vector** is the bag of the word alone. It has a 1 at the position of the word, and a 0 everywhere else.
* A **context vector** is the bag of its neighbors, the words around it. It is the sum of their one-hot vectors, so a neighbor that appears twice counts twice.

Let us make all three from a paragraph of the first book. The last two describe its word "_road_", with two neighbors on each side:

<Run>

```python
words = paragraphs[615]
i = words.index('road')
bag = bag_of_words(words, vocab)
one_hot = bag_of_words(['road'], vocab)
context = bag_of_words(words[i - 2:i] + words[i + 1:i + 3], vocab)
print(' '.join(words))
print('one-hot:', dict(one_hot))
print('context:', dict(context))
print()
print(f"{'position':>8} {'word':>8} {'bag':>4} {'one-hot':>8} {'context':>8}")
for word in dict.fromkeys(words):
    j = vocab[word]
    print(f'{j:>8} {word:>8} {bag[j]:>4} {one_hot[j]:>8} {context[j]:>8}')
print(f'the other {len(vocab) - len(bag):,} positions are 0 in all three')
```

```text
" which road leads to the wicked witch of the west ? " asked dorothy .
one-hot: {2615: 1}
context: {1: 1, 3475: 1, 1813: 1, 3225: 1}

position     word  bag  one-hot  context
       1        "    2        0        1
    3475    which    1        0        1
    2615     road    1        1        0
    1813    leads    1        0        1
    3225       to    1        0        1
    3150      the    2        0        0
    3495   wicked    1        0        0
    3529    witch    1        0        0
    2165       of    1        0        0
    3460     west    1        0        0
      40        ?    1        0        0
     201    asked    1        0        0
     933  dorothy    1        0        0
      15        .    1        0        0
the other 3,592 positions are 0 in all three
```

</Run>

* `{2615: 1}` is the complete one-hot vector of "_road_" in sparse notation: a 1 at position 2615, and 0 at the other 3,605 positions.
* The table has the same three vectors in its columns. The bag of words describes the whole paragraph, in which "_the_" and the quotation mark appear twice. Punctuation marks count as words.
* `dict.fromkeys()` removes repeated words and keeps their order.

A one-hot vector can tell words apart, but it says nothing about their meaning: "_road_" is as different from "_path_" as from "_queen_". The context vector is the one that the distributional hypothesis suggests, because words with similar neighbors get similar vectors.

:::tip
You will see all three again: bags of words describe documents in [Latent Semantic Analysis](latent-semantic-analysis), and one-hot and context vectors are the input and output of the network in [Word2Vec](word2vec).
:::

<Quiz hw="hw5" id="Q1">

**Q1** (0.2 pts): Give two sentences that have the same bag of words but different meanings. Then name an application for which this would not be a problem, and explain why.

</Quiz>

## Context Vectors

One paragraph says little about a word, so we add up its neighbors over all paragraphs in which it appears. The function `context_vectors()` does this for every word of the vocabulary:

```python showLineNumbers
def context_vectors(paragraphs: list[list[str]], vocab: dict[str, int], size: int) -> list[Counter[int]]:
    vectors = [Counter() for _ in vocab]
    for words in paragraphs:
        for i, word in enumerate(words):
            neighbors = words[max(0, i - size):i] + words[i + 1:i + 1 + size]
            if word in vocab: vectors[vocab[word]].update(bag_of_words(neighbors, vocab))
    return vectors
```

* L1: `paragraphs` are the texts as lists of words, `vocab` is the result of `vocabulary()`, and `size` is the number of words to look at on each side. The function returns the vector of each word in sparse notation, in the order of the vocabulary.
* L5: The words before position `i`, and the words after it. `max()` keeps the start from becoming negative at the beginning of a paragraph.
* L6: `update()` adds the counts of the neighbors to those that the word already has.

We apply it to the six books, and print a few of the counts of three words:

<Run>

```python
contexts = context_vectors(paragraphs, vocab, 2)
neighbors = ['the', ',', 'along', 'yellow', 'of', 'ev']
print(' ' * 5, *[f'{other:>7}' for other in neighbors])
for word in ['road', 'path', 'queen']:
    print(f'{word:>5}', *[f'{contexts[vocab[word]][vocab[other]]:>7}' for other in neighbors])
```

```text
          the       ,   along  yellow      of      ev
 road     139      39      20      16      25       0
 path      59      13       5       1       3       0
queen     123      41       0       0      51      17
```

</Run>

* Each row is a part of the vector of a word, and each column says how often a neighbor appears near it. The second column is the comma.
* "_road_" and "_path_" both appear near "_along_", and "_queen_" does not. "_Ev_" is a country in the books, which has a queen.

## Cosine Similarity

There are two common ways to compare vectors. The **Euclidean distance** is the length of the straight line between their end points. The **cosine similarity** depends only on the angle between them:

$$
\mathrm{cosine}(a, b) = \frac{a \cdot b}{\lVert a \rVert \, \lVert b \rVert} = \frac{\sum_i a_i b_i}{\sqrt{\sum_i a_i^2} \, \sqrt{\sum_i b_i^2}}
$$

The numerator is the **dot product**: multiply the numbers at the same positions, and add up the results. It is large if both vectors have large numbers at the same positions. The denominator divides by the lengths of the two vectors. The function `cosine()` calculates the similarity:

```python showLineNumbers
import math

def cosine(a: Counter[int], b: Counter[int]) -> float:
    dot = sum(count * b[i] for i, count in a.items())
    return dot / (math.hypot(*a.values()) * math.hypot(*b.values()))
```

* L3: `a` and `b` are two vectors from `bag_of_words()` or `context_vectors()`. The function returns 1 if they point in the same direction, and 0 if they have no word in common.
* L4: The dot product. It is enough to go through the positions in `a`, because all others would add 0. If a position is not in `b`, `b[i]` is 0.
* L5: [`math.hypot()`](https://docs.python.org/3/library/math.html#math.hypot) returns the length of a vector: the square root of the sum of its squared numbers. The `*` passes the counts as separate arguments.

The next run compares "_path_" with "_road_" and "_three_" in both ways:

<Run>

```python
print(f"{'':>14} {'distance':>9} {'cosine':>7}")
for a, b in [('path', 'road'), ('path', 'three')]:
    x, y = contexts[vocab[a]], contexts[vocab[b]]
    distance = math.hypot(*[x[i] - y[i] for i in x | y])
    print(f'{a} and {b:<5} {distance:>9.1f} {cosine(x, y):>7.2f}')
```

```text
                distance  cosine
path and road       97.3    0.95
path and three      55.4    0.61
```

</Run>

* The Euclidean distance is the length of the difference between the two vectors. `x | y` has all positions that appear in at least one of them.

By distance, "_path_" is closer to "_three_" than to "_road_". The reason is that "_road_" appears twice as often as "_path_", so its counts are larger, and its vector is longer. The cosine ignores the length, and finds the right pair:

![Three arrows from the same point: path is short, road is long and has a similar direction, and three has another direction. The end of path is closer to the end of three (55.4) than to the end of road (97.3)](/img/distributional_semantics/cosine.svg)

The function `nearest()` uses the cosine to find the most similar words:

```python showLineNumbers
def nearest(vectors: list[Counter[int]], vocab: dict[str, int], target: Counter[int], n: int) -> list[tuple[str, float]]:
    similarities = Counter({word: cosine(vector, target) for word, vector in zip(vocab, vectors)})
    return similarities.most_common(n)
```

* L1: `vectors` is the result of `context_vectors()` with the vector of each word of `vocab`, `target` is the vector to compare them with, and `n` is the number of words to find. The function returns the words with their similarities, the most similar one first.
* L2: Compare the vector of every word with the target. `zip()` pairs the words with their vectors, because both are in the same order.
* L3: `most_common()` works for any numbers, not only for counts, so it returns the words with the highest similarities.

Let us find the four nearest neighbors of four words:

<Run>

```python
for word in ['road', 'said', 'she', 'river']:
    found = nearest(contexts, vocab, contexts[vocab[word]], 5)[1:]
    print(f'{word:>5}:', '  '.join(f'{other:<9}  {similarity:.2f}' for other, similarity in found))
```

```text
 road: path       0.95  roof       0.95  gump       0.95  forest     0.95
 said: answered   0.99  replied    0.99  remarked   0.99  declared   0.99
  she: he         0.99  jim        0.91  now        0.90  eureka     0.90
river: kitten     0.94  sorceress  0.93  wall       0.93  roof       0.93
```

</Run>

* The first result is always the word itself, so `[1:]` leaves it out.
* Nobody told the program what these words mean, but it finds that "_said_" is similar to "_answered_" and "_replied_", and "_she_" to "_he_".
* Other results are poor: "_river_" is close to "_kitten_", and "_road_" to "_Gump_", a flying creature in the books. The similarities are all high, because "_the_" and the comma have some of the largest counts for all of these nouns.

The vectors still have a position for each of the 3,606 words, and most of these positions say little about the meaning of a word. The rest of this chapter looks for short vectors whose numbers together describe the meaning of a word. [Latent Semantic Analysis](latent-semantic-analysis) gets them from the counts themselves.

<Quiz hw="hw5" id="Q2">

**Q2** (0.2 pts): A search engine compares the bag of words of a short question with those of many documents. What kind of documents would it return first with the Euclidean distance, and why is the cosine similarity a better choice?

</Quiz>

## References

1. Source: [src/distributional_hypothesis.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/distributional_hypothesis.py).
2. [Distributional Structure](https://doi.org/10.1080/00437956.1954.11659520), Harris, Word, 10(2-3), 1954.
3. [math.hypot()](https://docs.python.org/3/library/math.html#math.hypot), Python documentation.
