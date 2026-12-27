---
title: Entropy and Perplexity
status: done
---

# Entropy and Perplexity

A good language model is rarely surprised by a text that it has not seen before. **Entropy** measures how uncertain a model is about the next word, and **perplexity** measures how surprised it is by the words of a real text. Perplexity gives us one number per model, so that models can be compared.

## Entropy

The **self-information** of an event measures how surprising it is. The less likely the event, the more we learn when it happens:

$$
I(x) = \log_2 \frac{1}{P(x)} = -\log_2 P(x)
$$

The result is measured in **bits**. One bit is what we learn from a yes-or-no question whose two answers are equally likely, such as whether a coin shows heads. Each such answer cuts the number of possibilities in half, which is why the logarithm has base 2. The function `self_information()` calculates it:

```python showLineNumbers
import math

def self_information(prob: float) -> float:
    return math.log2(1 / prob)
```

* L3: `prob` is the probability of an event. The function returns its self-information in bits.

<Run>

```python
for prob in [1.0, 0.5, 0.25, 0.01]: print(f'{prob:>4}: {self_information(prob):.2f} bits')
```

```text
 1.0: 0.00 bits
 0.5: 1.00 bits
0.25: 2.00 bits
0.01: 6.64 bits
```

</Run>

The number of bits says how many of these questions it takes to find out what happened:

* **1.0:** The event is certain, so there is nothing to ask.
* **0.5:** One question is enough, as for a coin.
* **0.25:** The suit of a playing card is one of four equally likely outcomes, and takes two questions: whether it is red or black, and then which of the two suits of that color it is.
* **0.01:** For one of 100 equally likely outcomes, six questions are not enough, because they can tell only $2^6 = 64$ outcomes apart, and seven are more than enough, because $2^7 = 128$. The exact value is between the two, 6.64.

A **probability distribution** gives a probability to every possible outcome, such as every word that could come next, and these probabilities sum to 1. Its **entropy** is the average self-information of the outcomes, where each one counts as much as it is likely:

$$
H(X) = \sum_{x} P(x) \cdot \log_2 \frac{1}{P(x)}
$$

The function `entropy()` calculates it for a set of next words:

```python showLineNumbers
from src.ngram_models import Unigram

def entropy(probs: Unigram) -> float:
    return sum(prob * self_information(prob) for prob in probs.values())
```

* L3: `probs` has the possible next words and their probabilities, such as `bigrams['said']`. The function returns the entropy in bits.

Let us see how uncertain the bigram model is after four different words:

<Run>

```python
from src.ngram_models import BOOKS, bigram_estimation, read_paragraphs
from src.sequence_probability import INIT, add_init

training = read_paragraphs(BOOKS[:6])
bigrams = bigram_estimation(add_init(training))
for prev in ['Emerald', 'Tin', 'said', 'the']: print(f'{prev:>7}: {entropy(bigrams[prev]):.2f} bits, {len(bigrams[prev]):>4} next words')
```

```text
Emerald: 0.04 bits,    2 next words
    Tin: 0.34 bits,    8 next words
   said: 3.88 bits,   92 next words
    the: 9.25 bits, 2400 next words
```

</Run>

* Entropy is 0 if one outcome is certain, and highest if all outcomes are equally likely. After "_Emerald_", it is almost 0, because the next word is nearly always "_City_".
* After "_the_", the model is as uncertain as if it had to choose among $2^{9.25} \approx 600$ equally likely words. This is fewer than the 2,400 words that it has seen there, because some of them are much more likely than others.

<Quiz hw="hw3" id="Q9">

**Q9** (0.2 pts): Many programs can complete your sentence while you type, but wrong suggestions are annoying. How could such a program use entropy to decide when to show a suggestion, and when to stay quiet?

</Quiz>

## Perplexity

Entropy describes the predictions of a model, but does not say whether they are right. To test a model, we give it a real text and measure how surprising each word is, given the word before it. The average over a text of $n$ words is called the **cross-entropy** of the model on this text:

$$
H = \frac{1}{n} \sum_{i=1}^{n} \log_2 \frac{1}{P(w_i|w_{i-1})}
$$

Averaging over one long text is enough, because the words and pairs that are common in the language are also common in the text. This is the idea of the [Shannon-McMillan-Breiman theorem](https://doi.org/10.1214/aop/1176991794). **Perplexity** turns the bits back into a number of choices:

$$
PP = 2^H = P(w_1, \ldots, w_n)^{-\frac{1}{n}}
$$

The right side shows that perplexity is another form of the [sequence probability](sequence-probability): the more likely the text, the lower the perplexity. The exponent $\frac{1}{n}$ removes the effect of the length, because a longer text always has a lower probability. The function `perplexity()` calculates it for any model:

```python showLineNumbers
from collections.abc import Callable

def perplexity(model: Callable[[str, str], float], paragraphs: list[list[str]]) -> float:
    logs = [math.log2(model(prev, curr)) for words in paragraphs for prev, curr in zip([INIT] + words, words)]
    return 2 ** (-sum(logs) / len(logs))
```

* L3: `model` is a function that takes a previous word and a current word and returns a probability, and `paragraphs` is the text to test it on. [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable) is the type of a function: first the types of its parameters, then that of its result. `perplexity()` returns one number for the whole text.
* L4: The log probability of every word in the text.

The easiest example is a die, which has six equally likely results:

<Run>

```python
dice = lambda prev, curr: 1 / 6
print(f"perplexity of a die: {perplexity(dice, [['3', '1', '6', '6']]):.1f}")
```

```text
perplexity of a die: 6.0
```

</Run>

A perplexity of 6 means that the model is as surprised, on average, as if each word were one of six equally likely ones. A perfect model, which gives every word of the text a probability of 1, has a perplexity of 1.

Let us measure the bigram model with [interpolation](smoothing#interpolation) on the two sentences from [Sequence Probability](sequence-probability#log-probabilities):

<Run>

```python
from src.smoothing import interpolated_bigram, unigram_smoothing

unigrams = unigram_smoothing(training)
model = lambda prev, curr: interpolated_bigram(bigrams, unigrams, prev, curr)
for sentence in ['Suddenly they heard a scream .', 'Suddenly a scream they heard .']:
    print(f'perplexity {perplexity(model, [sentence.split()]):.0f}: {sentence}')
```

```text
perplexity 105: Suddenly they heard a scream .
perplexity 229: Suddenly a scream they heard .
```

</Run>

Without smoothing, the second sentence had a probability of 0. Now both can be compared: the perplexity of the usual order is less than half of that of the other one.

With one number per model, we can finally compare the models of this chapter and choose the weight of the interpolation. This is the topic of [Model Evaluation](model-evaluation).

<Quiz hw="hw3" id="Q10">

**Q10** (0.3 pts): Team A reports that its model has a perplexity of 40 on news articles, and Team B reports 70 for its model on chat messages. Can you say which model is better? What would you ask both teams to do?

</Quiz>

## References

1. Source: [src/entropy_and_perplexity.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/entropy_and_perplexity.py).
2. [N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), Speech and Language Processing (3rd ed. draft), Jurafsky and Martin, 2026.
3. [Entropy](https://en.wikipedia.org/wiki/Entropy_\(information_theory\)), Wikipedia.
4. [Perplexity](https://en.wikipedia.org/wiki/Perplexity), Wikipedia.
5. [A Sandwich Proof of the Shannon-McMillan-Breiman Theorem](https://doi.org/10.1214/aop/1176991794), Algoet and Cover, The Annals of Probability, 16(2), 1988.
6. [Callable](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable), Python documentation.
