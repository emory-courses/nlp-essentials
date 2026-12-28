---
title: N-gram Models
status: done
---

# N-gram Models

A **language model** assigns a probability to every word that could come next in a text. An **n-gram** is a sequence of _n_ words in a row, and an **n-gram model** gets its probabilities by counting n-grams in a large text. The sentence "_The road was long._" has five **unigrams** (_The_, _road_, _was_, _long_ and the period), four **bigrams** (such as _The road_) and three **trigrams** (such as _The road was_).

## Training Text

A model learns from a **training text**. Ours is the first six books of the Oz series by L. Frank Baum, in [dat/oz/](https://github.com/emory-courses/nlp-essentials/tree/main/dat/oz), which begin with [The Wonderful Wizard of Oz](https://en.wikipedia.org/wiki/The_Wonderful_Wizard_of_Oz). The seventh file, [Tik-Tok of Oz](https://en.wikipedia.org/wiki/Tik-Tok_of_Oz), is the eighth book of the series, and is kept apart to test our models. The function `read_paragraphs()` reads the books and splits them into words:

```python showLineNumbers
from pathlib import Path
from src.pattern_based_tokenization import tokenize_pattern

BOOKS = sorted(Path('dat/oz').glob('*.txt'))

def read_paragraphs(paths: list[Path]) -> list[list[str]]:
    paragraphs = []
    for path in paths:
        with open(path) as fin:
            paragraphs += [tokenize_pattern(line) for line in fin if line.strip()]
    return paragraphs
```

* L4: A [`Path`](https://docs.python.org/3/library/pathlib.html) is a file or folder. `glob('*.txt')` finds all files in the folder whose names end with ".txt", and `sorted()` puts them in the order of their names, which start with the number of the book.
* L6: `paths` is a list of text files. The function returns a list of paragraphs, each of which is a list of words.
* L10: Every line of these files is a paragraph. Lines without any text are skipped.

<Run>

```python
training = read_paragraphs(BOOKS[:6])
print('paragraphs:', len(training))
print(training[600])
```

```text
paragraphs: 8499
['"', 'There', 'is', 'only', 'one', 'thing', 'we', 'can', 'do', ',', '"', 'returned', 'the', 'Lion', ',', '"', 'and', 'that', 'is', 'to', 'go', 'to', 'the', 'land', 'of', 'the', 'Winkies', ',', 'seek', 'out', 'the', 'Wicked', 'Witch', ',', 'and', 'destroy', 'her', '.', '"']
```

</Run>

Punctuation marks and the parts of contractions, such as "_n't_", are words too in this chapter, because a model that writes text must produce them as well.

## Unigram Models

A **unigram model** ignores the words before. The probability of a word is its share of all words in the training text:

$$
P(w_i) = \frac{\#(w_i)}{\sum_{w_k \in V} \#(w_k)}
$$

where $\#(w_i)$ is the number of times $w_i$ appears, and $V$ is the **vocabulary**, the set of all distinct words. The function `unigram_count()` counts the words:

```python showLineNumbers
from collections import Counter

def unigram_count(paragraphs: list[list[str]]) -> Counter[str]:
    return Counter(word for words in paragraphs for word in words)
```

* L3: `paragraphs` is the result of `read_paragraphs()`. The function returns how many times each word appears.

The function `unigram_estimation()` turns the counts into probabilities:

```python showLineNumbers
from typing import TypeAlias

Unigram: TypeAlias = dict[str, float]

def unigram_estimation(paragraphs: list[list[str]]) -> Unigram:
    counts = unigram_count(paragraphs)
    total = counts.total()
    return {word: count / total for word, count in counts.items()}
```

* L3: A [type alias](https://docs.python.org/3/library/typing.html#type-aliases) gives a type a shorter name. A `Unigram` is a dictionary from words to their probabilities.
* L5: `paragraphs` is the training text. The function returns the probability of every word in it.

To look at the results, `top()` finds the words with the highest probabilities:

```python showLineNumbers
def top(probs: Unigram, n: int) -> list[tuple[str, float]]:
    return sorted(probs.items(), key=lambda item: item[1], reverse=True)[:n]
```

* L1: `probs` has words and their probabilities, and `n` is how many to return. The function returns pairs of a word and its probability, starting with the most probable word.
* L2: A [`lambda`](https://docs.python.org/3/tutorial/controlflow.html#lambda-expressions) is a small function without a name. This one takes an `item`, a pair of a word and its probability, and returns the probability, by which the pairs are sorted.

The first run prints the five most probable words, and the second one the most probable words that appear only with a capital letter:

<Run>

```python
unigrams = unigram_estimation(training)
for word, prob in top(unigrams, 5): print(f'{word:>4} {prob:.4f}')
```

```text
   , 0.0568
 the 0.0531
   " 0.0514
   . 0.0415
 and 0.0301
```

</Run>

<Run>

```python
names = {word: prob for word, prob in unigrams.items() if word[0].isupper() and word.lower() not in unigrams}
for word, prob in top(names, 8): print(f'{word:>8} {prob:.4f}')
```

```text
 Dorothy 0.0054
      Oz 0.0020
    Ozma 0.0017
 Billina 0.0008
    Toto 0.0007
    Nome 0.0007
     Jim 0.0005
  Glinda 0.0005
```

</Run>

The words of the first list are common in most English stories, while those of the second one clearly point to these books. A unigram model captures what a text is about, but it always predicts the same next word, a comma, whatever comes before it.

<Quiz hw="hw3" id="Q1">

**Q1** (0.2 pts): Suppose that you want to find out which of two known authors wrote an unsigned story. Would you compare the unigram probabilities of names and topic words, or those of common words such as "_the_" and "_upon_", and why?

</Quiz>

## Bigram Models

A **bigram model** looks at one word before. It estimates the **conditional probability** $P(w_i|w_{i-1})$, the probability of $w_i$ given that the previous word is $w_{i-1}$:

$$
P(w_i|w_{i-1}) = \frac{\#(w_{i-1},w_i)}{\sum_{w_k \in V} \#(w_{i-1},w_k)}
$$

where $\#(w_{i-1},w_i)$ is the number of times the two words appear next to each other in this order. The function `bigram_count()` counts the words that follow each word:

```python showLineNumbers
from collections import defaultdict

def bigram_count(paragraphs: list[list[str]]) -> dict[str, Counter[str]]:
    counts = defaultdict(Counter)
    for words in paragraphs:
        for prev, curr in zip(words, words[1:]):
            counts[prev][curr] += 1
    return counts
```

* L3: `paragraphs` is the training text. The function returns a dictionary in which each word has a counter of the words that follow it.
* L4: A [`defaultdict`](https://docs.python.org/3/library/collections.html#collections.defaultdict) creates a value for a key that it does not have yet, here an empty `Counter`.

The function `bigram_estimation()` divides each count by the total of its counter:

```python showLineNumbers
Bigram: TypeAlias = dict[str, Unigram]

def bigram_estimation(paragraphs: list[list[str]]) -> Bigram:
    bigrams = {}
    for prev, counter in bigram_count(paragraphs).items():
        total = counter.total()
        bigrams[prev] = {curr: count / total for curr, count in counter.items()}
    return bigrams
```

* L1: A `Bigram` is a dictionary from each previous word to the probabilities of the words after it.
* L3: `paragraphs` is the training text. The function returns these probabilities, so $P(w_i|w_{i-1})$ is `bigrams[prev][curr]`.

<Run>

```python
bigrams = bigram_estimation(training)
for prev in ['said', 'the', 'Emerald']:
    print(f'after "{prev}":')
    for curr, prob in top(bigrams[prev], 6): print(f'{curr:>9} {prob:.3f}')
    print()
```

```text
after "said":
      the 0.365
  Dorothy 0.131
        , 0.071
        : 0.055
       to 0.046
       he 0.044

after "the":
Scarecrow 0.038
      Tin 0.022
   Wizard 0.021
   little 0.018
     King 0.016
  Emerald 0.014

after "Emerald":
     City 0.996
        , 0.004

```

</Run>

* One word of context changes the predictions completely. "_Dorothy_" has a probability of 0.005 in the unigram model, but 0.131 after "_said_".
* The model has learned some grammar without any rules: mostly nouns and adjectives come after "_the_", and often a speaker after "_said_".
* After "_Emerald_", the model is almost certain. After "_the_", many words are possible, and none of them is likely.

<Quiz hw="hw3" id="Q2">

**Q2** (0.2 pts): The keyboard of a phone suggests the next word. Would you train its bigram model on your own messages, or on messages of millions of other people? What would each model be better at?

</Quiz>

## Longer Contexts

If one word of context helps, more words should help more. In "_the Emerald City of_", the last word alone says little about what comes next, but all four together say a lot. The problem is that a model can only count what it has seen. The function `get_ngrams()` lists all n-grams of a text:

```python showLineNumbers
def get_ngrams(paragraphs: list[list[str]], n: int) -> list[tuple[str, ...]]:
    return [tuple(words[i:i + n]) for words in paragraphs for i in range(len(words) - n + 1)]
```

* L1: `paragraphs` is a text, and `n` is the number of words in an n-gram. The function returns the n-grams of each paragraph as tuples, which can be stored in a set, unlike lists.

The following run measures how many n-grams of Tik-Tok of Oz never appear in the six training books:

<Run>

```python
test = read_paragraphs(BOOKS[6:])
for n in range(1, 6):
    seen = set(get_ngrams(training, n))
    ngrams = get_ngrams(test, n)
    unseen = sum(ngram not in seen for ngram in ngrams)
    print(f'{n}-grams: {unseen / len(ngrams):>4.0%} unseen')
```

```text
1-grams:   5% unseen
2-grams:  30% unseen
3-grams:  66% unseen
4-grams:  87% unseen
5-grams:  96% unseen
```

</Run>

Although all seven books have the same author, the same world and many of the same characters, two of three trigrams in the new book are unseen, and almost all 5-grams. This is called **data sparsity**. More text helps, but every added word of context multiplies the number of possible n-grams, so no amount of text is enough for long contexts.

This is why we use bigrams in this chapter: they are the simplest model that uses context, and every idea that follows works the same way for longer n-grams. A trigram model, which looks at the last two words, is used in [Decoding Strategies](../decoding_strategies/trigram-model).

So far, our models predict one word at a time. [Sequence Probability](sequence-probability) combines these predictions into the probability of a whole text.

<Quiz hw="hw3" id="Q3">

**Q3** (0.2 pts): Suppose that you train a 5-gram model on the six books, and let it write a new story by choosing each word from the ones that followed the last four words. What would the story look like, and why?

</Quiz>

## References

1. Source: [src/ngram_models.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/ngram_models.py).
2. [N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), Speech and Language Processing (3rd ed. draft), Jurafsky and Martin, 2026.
3. [pathlib: Object-oriented Filesystem Paths](https://docs.python.org/3/library/pathlib.html), Python documentation.
4. [Type aliases](https://docs.python.org/3/library/typing.html#type-aliases), Python documentation.
5. [Lambda expressions](https://docs.python.org/3/tutorial/controlflow.html#lambda-expressions), Python documentation.
6. [defaultdict](https://docs.python.org/3/library/collections.html#collections.defaultdict), Python documentation.
