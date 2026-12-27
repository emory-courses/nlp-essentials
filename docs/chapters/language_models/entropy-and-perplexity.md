---
title: Entropy and Perplexity
---

# Entropy and Perplexity

A good language model is rarely surprised by a text that it has not seen before. **Entropy** measures how uncertain a model is about the next word, and **perplexity** measures how surprised it is by the words of a real text. Perplexity gives us one number per model, so we can finally compare the models of this chapter.

## Entropy

The **self-information** of an event measures how surprising it is. The less likely the event, the more we learn when it happens:

$$
I(x) = \log_2 \frac{1}{P(x)} = -\log_2 P(x)
$$

With a logarithm of base 2, the unit is a **bit**, the information in one toss of a coin. The function `self_information()` calculates it:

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

Something certain tells us nothing. Two tosses of a coin have four equally likely outcomes, and take two bits.

The **entropy** of a probability distribution is its average self-information, where each outcome counts as much as it is likely:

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

**Q9** (0.2 pts): An email program can complete your sentence while you type, but wrong suggestions are annoying. How could it use entropy to decide when to show a suggestion, and when to stay quiet?

</Quiz>

## Perplexity

Entropy describes the predictions of a model, but does not say whether they are right. To test a model, we give it a real text and measure how surprising each word is, given the word before it. The average over a text of $n$ words is called the **cross-entropy** of the model on this text:

$$
H = \frac{1}{n} \sum_{i=1}^{n} \log_2 \frac{1}{P(w_i|w_{i-1})}
$$

Averaging over one long text is enough, because the words and pairs that are common in the language are also common in the text. **Perplexity** turns the bits back into a number of choices:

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
print(f"{perplexity(dice, [['3', '1', '6', '6']]):.1f}")
```

```text
6.0
```

</Run>

A perplexity of 6 means that the model is as uncertain as if it had to choose among six equally likely words each time. A perfect model, which gives every word of the text a probability of 1, has a perplexity of 1.

<Quiz hw="hw3" id="Q10">

**Q10** (0.2 pts): Team A reports that its model has a perplexity of 40 on news articles, and Team B reports 70 for its model on chat messages. Can you say which model is better? What would you ask both teams to do?

</Quiz>

## Model Comparison

Let us compare three models: unigrams and bigrams with [Laplace smoothing](smoothing#laplace-smoothing), and bigrams with [interpolation](smoothing#interpolation). Each is tested on the text that it was trained on, and on Tik-Tok of Oz, which it has never seen:

<Run>

```python
from src.smoothing import bigram_smoothing, interpolated_bigram, smoothed_bigram, smoothed_unigram, unigram_smoothing

test = read_paragraphs(BOOKS[6:])
unigrams, laplace = unigram_smoothing(training), bigram_smoothing(add_init(training))
models = {
    'unigram, Laplace': lambda prev, curr: smoothed_unigram(unigrams, curr),
    'bigram, Laplace': lambda prev, curr: smoothed_bigram(laplace, prev, curr),
    'bigram, interpolated': lambda prev, curr: interpolated_bigram(bigrams, unigrams, prev, curr)
}
print(f"{'':<20} {'training':>8} {'test':>5}")
for name, model in models.items(): print(f'{name:<20} {perplexity(model, training):>8.0f} {perplexity(model, test):>5.0f}')
```

```text
                     training  test
unigram, Laplace          488   664
bigram, Laplace           656  1157
bigram, interpolated       63   239
```

</Run>

* The bigram model with Laplace smoothing is worse than the unigram model, which ignores the previous word completely. The [84% of the probability](smoothing#smoothed-bigrams) that it gives to unseen pairs costs more than the context gains.
* With interpolation, the same bigrams are almost three times better than the unigram model. How a model handles what it has not seen matters more here than how much context it uses.
* Every model does better on the training text, and the interpolated one looks almost four times better there. The pairs of the training text are exactly the ones that it counted, so this number says how well the model remembers, not how well it predicts. A model must be judged on **test data**, which it has never seen.

<Quiz hw="hw3" id="Q11">

**Q11** (0.2 pts): A company shows that its new LLM has a very low perplexity on a famous novel. Why does this say little about the quality of the model, and which text would you use instead?

</Quiz>

## Development Data

The weight of the interpolation was 0.5 so far. We could try several weights and keep the one with the lowest perplexity on Tik-Tok of Oz, but then this book would no longer be unseen: the weight would be chosen to fit it. Instead, we set aside a third text, the **development data**. We train on the first five books, choose the weight on the sixth, and use the test data only once at the end:

<Run>

```python
development = read_paragraphs(BOOKS[5:6])
first = read_paragraphs(BOOKS[:5])
first_unigrams, first_bigrams = unigram_smoothing(first), bigram_estimation(add_init(first))
for weight in [0.1, 0.3, 0.5, 0.7, 0.9]:
    model = lambda prev, curr: interpolated_bigram(first_bigrams, first_unigrams, prev, curr, weight)
    print(f'weight {weight}: {perplexity(model, development):.0f}')
```

```text
weight 0.1: 319
weight 0.3: 223
weight 0.5: 190
weight 0.7: 181
weight 0.9: 207
```

</Run>

A weight of 0.7 is best on the sixth book. Too much weight on the unigrams wastes the context, and too much on the bigrams leaves too little for unseen pairs. Now we train on all six books again, and test this weight:

<Run>

```python
final = lambda prev, curr: interpolated_bigram(bigrams, unigrams, prev, curr, 0.7)
print(f'test, weight 0.7: {perplexity(final, test):.0f}')
```

```text
test, weight 0.7: 231
```

</Run>

The perplexity falls from 239 to 231. This way of working, with one text to train, one to choose the settings, and one to test, is the same for every model in this book.

Our best model still chooses as if among 231 words each time, because it sees only one word of context. [Language Models in LLMs](language-models-in-llms) looks at a model that sees the whole text before the next word.

## References

1. Source: [src/entropy_and_perplexity.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/entropy_and_perplexity.py).
2. [N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), Speech and Language Processing (3rd ed. draft), Jurafsky and Martin, 2026.
3. [Entropy](https://en.wikipedia.org/wiki/Entropy_\(information_theory\)), Wikipedia.
4. [Perplexity](https://en.wikipedia.org/wiki/Perplexity), Wikipedia.
5. [Shannon-McMillan-Breiman theorem](https://www.sciencedirect.com/science/article/pii/088523089190016J?via=ihub), on why one long text is enough.
6. [Callable](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable), Python documentation.
