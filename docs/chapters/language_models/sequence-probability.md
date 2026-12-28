---
title: Sequence Probability
status: done
---

# Sequence Probability

A language model can also say how likely a whole text is. The **sequence probability** $P(w_1, \ldots, w_n)$ is the probability that a text consists of exactly these words in this order. It lets us compare texts: a good model gives a higher probability to a sentence that people would write than to the same words in a random order.

## Chain Rule

We cannot count whole sentences, because [most long sequences never appear twice](n-gram-models#longer-contexts). The **chain rule** of probability splits the problem into one prediction per word:

$$
P(w_1, \ldots, w_n) = P(w_1) \cdot P(w_2|w_1) \cdot P(w_3|w_1, w_2) \cdots P(w_n|w_1, \ldots, w_{n-1})
$$

For the sentence "_they heard a scream_", this means:

$$
P(\textit{they, heard, a, scream}) = P(\textit{they}) \cdot P(\textit{heard}|\textit{they}) \cdot P(\textit{a}|\textit{they, heard}) \cdot P(\textit{scream}|\textit{they, heard, a})
$$

This is always true, for any model. It also means that a model that predicts the next word can score any text. The last factors, however, still depend on almost the whole sentence, which is as hard to count as the sentence itself.

## Markov Assumption

The **Markov assumption** says that the next word depends only on the last few words. In a bigram model, it depends only on the last one:

$$
P(w_1, \ldots, w_n) \approx P(w_1) \cdot P(w_2|w_1) \cdot P(w_3|w_2) \cdots P(w_n|w_{n-1})
$$

Now every factor is a probability that we can count, such as $P(\textit{scream}|\textit{a})$. The price is that the model forgets everything before the last word.

The probabilities in [N-gram Models](n-gram-models) are shares of counts, which seems an obvious choice, but there is a reason behind it. Of all the probabilities that a bigram model could use, these shares give the training text the highest sequence probability. Choosing a model this way is called **maximum likelihood estimation**.

<Quiz hw="hw3" id="Q4">

**Q4** (0.2 pts): Give a kind of sentence in which the word just before is enough to predict the next one, and a kind in which it is not. What does the bigram model get wrong in the second case?

</Quiz>

## Initial Words

The first factor, $P(w_1)$, is still a unigram probability, which is misleading. "_the_" is far more frequent than "_The_", but a paragraph rarely begins with it. The solution is an artificial word at the beginning of each paragraph, `[INIT]`, so that the first real word has a previous word as well:

$$
P(w_1, \ldots, w_n) \approx \prod_{i=1}^{n} P(w_i|w_{i-1}) \quad \text{with } w_0 = \text{[INIT]}
$$

The function `add_init()` adds it to a text:

```python showLineNumbers
INIT = '[INIT]'

def add_init(paragraphs: list[list[str]]) -> list[list[str]]:
    return [[INIT] + words for words in paragraphs]
```

* L1: `tokenize_pattern()` would split "_[INIT]_" at the brackets, so no word of a book can be the same as this one.
* L3: `paragraphs` is a text as a list of paragraphs. The function returns the same paragraphs with `INIT` before the first word.

The bigram model needs no change, because `[INIT]` is counted like any other previous word:

<Run>

```python
from src.ngram_models import BOOKS, Bigram, bigram_estimation, read_paragraphs

training = read_paragraphs(BOOKS[:6])
bigrams = bigram_estimation(add_init(training))
print(f"P(The | [INIT]): {bigrams[INIT]['The']:.4f}")
print(f"P(the | [INIT]): {bigrams[INIT].get('the', 0):.4f}")
```

```text
P(The | [INIT]): 0.0691
P(the | [INIT]): 0.0004
```

</Run>

<Quiz hw="hw3" id="Q5">

**Q5** (0.2 pts): LLMs are trained on millions of documents, such as recipes, news and emails, which are joined into one long text. What would a model get wrong at the beginning of a document if nothing marked where one starts, and why?

</Quiz>

## Log Probabilities

Multiplying many small numbers has a practical problem. A text of 200 words with a probability of 0.01 each has a probability of $10^{-400}$, which is smaller than any number above 0 that Python can store as a float:

<Run>

```python
import math

print('product of 100 words:    ', 0.01 ** 100)
print('product of 200 words:    ', 0.01 ** 200)
print('sum of logs of 200 words:', math.log(0.01) * 200)
```

```text
product of 100 words:     1.000000000000002e-200
product of 200 words:     0.0
sum of logs of 200 words: -921.0340371976182
```

</Run>

The product of 200 words becomes exactly 0. The last line avoids this with the logarithm, which turns a product into a sum:

$$
\log \prod_{i=1}^{n} P(w_i|w_{i-1}) = \sum_{i=1}^{n} \log P(w_i|w_{i-1})
$$

A **log probability** is 0 for a probability of 1, and negative for all others. A higher probability always has a higher logarithm, so comparing two texts gives the same answer. The function `sequence_probability()` adds up the log probabilities of a text:

```python showLineNumbers
def sequence_probability(bigrams: Bigram, words: list[str]) -> float:
    total = 0.0
    for prev, curr in zip([INIT] + words, words):
        prob = bigrams.get(prev, {}).get(curr, 0)
        if prob == 0: return -math.inf
        total += math.log(prob)
    return total
```

* L1: `bigrams` is a model from `bigram_estimation()`, trained with `add_init()`, and `words` is the text to score. The function returns the natural logarithm of its probability.
* L3: The first list has `INIT` in front, so each word is paired with the word before it.
* L4: The probability is 0 if the previous word is unknown, or if the current word never followed it.
* L5: The logarithm of 0 does not exist, and `math.log(0)` stops with an error. As a probability gets closer to 0, its logarithm falls without limit, so the function returns negative infinity.

Let us score a sentence from Tik-Tok of Oz, and the same words in another order:

<Run>

```python
for sentence in ['Suddenly they heard a scream .', 'Suddenly a scream they heard .']:
    print(f'log probability {sequence_probability(bigrams, sentence.split()):>6.2f}: {sentence}')
```

```text
log probability -24.35: Suddenly they heard a scream .
log probability   -inf: Suddenly a scream they heard .
```

</Run>

The sentences are written with a space between all tokens, so that `split()` gives the same tokens as `tokenize_pattern()`.

The model prefers the right order, but only because "_they_" never follows "_scream_" in the training books, which makes the other order impossible. Real sentences have the same problem:

<Run>

```python
sentence = 'Polychrome looked at him wonderingly .'.split()
for prev, curr in zip([INIT] + sentence, sentence):
    label = f'P({curr} | {prev})'
    print(f'{label:>22}: {bigrams[prev].get(curr, 0):.4f}')

test = read_paragraphs(BOOKS[6:])
known = {word for words in training for word in words}
zeros = [words for words in test if sequence_probability(bigrams, words) == -math.inf]
unknown = sum(any(word not in known for word in words) for words in zeros)
print(f'{len(zeros)} of {len(test)} paragraphs have probability 0')
print(f'{unknown} with an unknown word, {len(zeros) - unknown} only with unseen pairs')
```

```text
P(Polychrome | [INIT]): 0.0002
P(looked | Polychrome): 0.0000
        P(at | looked): 0.3294
           P(him | at): 0.0300
  P(wonderingly | him): 0.0012
    P(. | wonderingly): 0.5000
1550 of 1606 paragraphs have probability 0
1169 with an unknown word, 381 only with unseen pairs
```

</Run>

* The sentence is from Tik-Tok of Oz, and the model knows all of its words. In the training books, however, "_Polychrome_" is never followed by "_looked_", so this single pair makes the whole product 0.
* In total, 97% of the paragraphs of the new book have a probability of 0: 1,169 of them contain a word that is not in the training books, and the other 381 fail only because of unseen pairs. The model cannot say which of them is more likely than another.

A word or a pair that was never seen is not impossible. [Smoothing](smoothing) gives both a small probability of their own.

<Quiz hw="hw3" id="Q6">

**Q6** (0.2 pts): A translation system finds two possible English translations of the same sentence. How can sequence probabilities help it choose, and when could they make it choose the wrong one?

</Quiz>

## References

1. Source: [src/sequence_probability.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/sequence_probability.py).
2. [N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), Speech and Language Processing (3rd ed. draft), Jurafsky and Martin, 2026.
3. [Maximum likelihood estimation](https://en.wikipedia.org/wiki/Maximum_likelihood_estimation), Wikipedia.
