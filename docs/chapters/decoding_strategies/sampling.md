---
title: Sampling
status: done
---

# Sampling

import SamplingSliders from '@site/src/components/SamplingSliders';

**Sampling** chooses the next word at random, according to the probabilities of the model. A word with a probability of 0.3 is chosen in about 30% of the cases, so the same input can lead to a different text each time. The question is how much to leave to chance.

## Random Choice

Python can choose at random with given weights. The next run chooses 1,000 times among the words that follow a quotation mark and "_said_" in the [trigram model](trigram-model), and compares how often each word was chosen with its probability:

<Run>

```python
import random
from collections import Counter
from src.ngram_models import BOOKS, read_paragraphs, top
from src.trigram_model import add_boundaries, trigram_estimation

training = add_boundaries(read_paragraphs(BOOKS[:6]))
trigrams = trigram_estimation(training)
probs = trigrams['"', 'said']
counts = Counter(random.Random(0).choices(list(probs), weights=probs.values(), k=1000))
print(f"{'':>7} {'probability':>11} {'chosen':>7}")
for pair, prob in top(probs, 5): print(f'{pair[1]:>7} {prob:>11.3f} {counts[pair] / 1000:>7.3f}')
```

```text
        probability  chosen
    the       0.499   0.508
Dorothy       0.181   0.175
     he       0.052   0.058
    Tip       0.032   0.031
 Button       0.022   0.019
```

</Run>

* `random.Random(0)` creates a [random number generator](https://docs.python.org/3/library/random.html#random.Random). The 0 is its **seed**: with the same seed, the generator makes the same choices, so you get the same output as on this page.
* `choices()` returns a list of `k` items, chosen with the given `weights`.

The words are chosen about as often as they appear in the books. Greedy search would have taken "_the_" 1,000 times.

## Temperature

The **temperature** $T$ changes how much sampling prefers the probable words. Every probability is raised to the power of $1/T$, and the results are divided by their sum, so that they add up to 1 again:

$$
P_T(w_i) = \frac{P(w_i)^{1/T}}{\sum_{w_k \in V} P(w_k)^{1/T}}
$$

```python showLineNumbers
from src.trigram_model import Pair

def apply_temperature(probs: dict[Pair, float], temperature: float) -> dict[Pair, float]:
    highest = max(probs.values())
    weights = {pair: (prob / highest) ** (1 / temperature) for pair, prob in probs.items()}
    total = sum(weights.values())
    return {pair: weight / total for pair, weight in weights.items()}
```

* L3: `probs` has the probabilities of the next pairs, whose second words are the possible next words, and `temperature` is $T$, a number above 0. The function returns the new probabilities.
* L4-5: Divide by the highest probability first. This does not change the result, but without it, a very low temperature would round all weights to 0.

<Run>

```python
temperatures = [0.2, 0.5, 1.0, 2.0]
print(f"{'':>7}", *[f'T = {t}' for t in temperatures])
for word in ['the', 'Dorothy', 'Ozma']:
    print(f'{word:>7}', *[f"{apply_temperature(probs, t)['said', word]:>7.3f}" for t in temperatures])
```

```text
        T = 0.2 T = 0.5 T = 1.0 T = 2.0
    the   0.994   0.864   0.499   0.162
Dorothy   0.006   0.113   0.181   0.098
   Ozma   0.000   0.002   0.021   0.033
```

</Run>

* At $T = 1$, the probabilities are those of the model.
* A lower temperature moves probability to the top. At 0.2, "_the_" is almost certain, which is close to greedy search.
* A higher temperature makes the probabilities more equal. At 2, "_Ozma_" is more probable than in the model, and "_the_" much less.

The name comes from physics, where particles move more randomly when it is hot.

<Quiz hw="hw4" id="Q5">

**Q5** (0.2 pts): The temperature has almost no effect on some words of an answer, and a strong effect on others. Where in the answer of an LLM would you expect each, and why?

</Quiz>

## Top-k and Top-p

Most words that could come next are very improbable, but there are many of them. Each is rarely chosen, but together they are chosen often, and a single strange word can ruin a sentence. Two methods remove them before the choice. **Top-k** keeps the `k` most probable words:

```python showLineNumbers
def top_k(probs: dict[Pair, float], k: int) -> dict[Pair, float]:
    kept = top(probs, k)
    total = sum(prob for _, prob in kept)
    return {pair: prob / total for pair, prob in kept}
```

* L1: `probs` has the probabilities of the next pairs, and `k` is the number of words to keep. The function returns the kept words, with probabilities that add up to 1.

**Top-p**, also called nucleus sampling, keeps the most probable words until their probabilities add up to at least `p`:

```python showLineNumbers
def top_p(probs: dict[Pair, float], p: float) -> dict[Pair, float]:
    kept, total = {}, 0.0
    for pair, prob in top(probs, len(probs)):
        kept[pair] = prob
        total += prob
        if total >= p: break
    return {pair: prob / total for pair, prob in kept.items()}
```

* L1: `p` is the total probability to keep, between 0 and 1. The function returns the kept words, as in `top_k()`.
* L3: Go through all words, from the most probable to the least probable one.

The sliders show what the temperature and top-p do to the probabilities of the next word, after four pairs of words. The temperature is applied first:

<SamplingSliders />

The next run counts the words that remain after the same four pairs. For top-k, the table also shows how much of the probability the kept words had before:

<Run>

```python
print(f"{'':>11} {'all words':>9} {'top-k (k = 5)':>17} {'top-p (p = 0.9)':>15}")
for start in [('the', 'Emerald'), ('looked', 'at'), ('"', 'said'), ('of', 'the')]:
    after = trigrams[start]
    covered = sum(after[pair] for pair in top_k(after, 5))
    print(f"{' '.join(start):>11} {len(after):>9} {len(top_k(after, 5)):>10} ({covered:>4.0%}) {len(top_p(after, 0.9)):>15}")
```

```text
            all words     top-k (k = 5) top-p (p = 0.9)
the Emerald         2          2 (100%)               1
  looked at        17          5 ( 71%)               9
     " said        48          5 ( 79%)              13
     of the       657          5 ( 10%)             476
```

</Run>

<Quiz hw="hw4" id="Q6">

**Q6** (0.2 pts): Use the table above to explain where top-k with a fixed `k` keeps too few words, and where it can keep too many. How does top-p deal with both?

</Quiz>

## Text Quality

The function `sample()` puts everything together. It is the loop of `greedy_search()`, but with a random choice:

```python showLineNumbers
from src.trigram_model import Trigram

def sample(trigrams: Trigram, start: Pair, length: int, rng: random.Random, temperature: float = 1.0, p: float = 1.0) -> list[Pair]:
    sequence = [start]
    while len(sequence) < length and sequence[-1] in trigrams:
        probs = top_p(apply_temperature(trigrams[sequence[-1]], temperature), p)
        sequence.append(rng.choices(list(probs), weights=probs.values())[0])
    return sequence
```

* L3: `rng` is a random number generator. The other parameters are those of [`greedy_search()`](greedy-search#generation-loop) and of the functions above. The function returns the pairs that were written, with the first one included.
* L6: The temperature is applied first, then top-p. With the default values, both leave the probabilities as they are.
* L7: `choices()` returns a list, here with one pair.

The next run continues the same two words as in [Beam Search](beam-search#beam) with six settings:

<Run>

```python
from src.trigram_model import join_pairs

settings = {'T = 0.2': (0.2, 1.0), 'T = 0.5': (0.5, 1.0), 'T = 1': (1.0, 1.0), 'T = 2': (2.0, 1.0), 'p = 0.5': (1.0, 0.5), 'p = 0.9': (1.0, 0.9)}
for name, (temperature, p) in settings.items():
    print(f"{name:>7}: {join_pairs(sample(trigrams, ('When', 'they'), 20, random.Random(3), temperature, p))}")
```

```text
T = 0.2: When they were all made of flesh and blood and bone , and the Wizard , " said the Scarecrow ,
T = 0.5: When they were , indeed , " said the King , " announced the boy . [END]
  T = 1: When they had learned from some unknown source . Looking through this forest ? " asked Dorothy . " How ?
  T = 2: When they had generously saved him from death . She wore a troubled face . The path came to show them
p = 0.5: When they were now close to the Emerald City , and the poor man howled loudly for mercy and made him
p = 0.9: When they had entered . They have n't the end of the dome they found themselves in a most gorgeous suit
```

</Run>

* At `T = 0.2`, the text slides into the loop of greedy search.
* The other settings avoid the loop. Their sentences are more varied than those of beam search.

One text for each setting says little about a random choice. The function `different_trigrams()` measures many texts by the share of trigrams that are different, which falls when the texts repeat themselves:

```python showLineNumbers
from src.ngram_models import get_ngrams

def different_trigrams(texts: list[list[Pair]], n: int = 5000) -> float:
    ngrams = get_ngrams(texts, 2)[:n]
    return len(set(ngrams)) / len(ngrams)
```

* L3: `texts` are sequences of pairs, as `sample()` returns them. The function returns the share of different trigrams.
* L4: Two neighboring pairs share a word, so they are one trigram. Use only the first `n` of them: a longer text repeats more, so all settings must be measured on the same length.

The next run takes 1,000 random paragraphs of the books, and writes 1,000 texts with each setting that begin with the same word. For [beam search](beam-search#limits) with a beam size of 5, it shows only the average length of the texts:

<Run>

```python
from src.beam_search import beam_search

books = [list(zip(words, words[1:])) for words in random.Random(0).sample(training, 1000)]
beams = {start: beam_search(trigrams, start, 300, 5)[0][0] for start in {book[0] for book in books}}
results = {'books': books, 'beam': [beams[book[0]] for book in books]}
for name, (temperature, p) in settings.items():
    rng = random.Random(0)
    results[name] = [sample(trigrams, book[0], 300, rng, temperature, p) for book in books]

print(f"{'':>7} {'different trigrams':>18} {'words per text':>14}")
for name, texts in results.items():
    different = '' if name == 'beam' else f'{different_trigrams(texts):.0%}'
    print(f'{name:>7} {different:>18} {sum(len(text) - 1 for text in texts) / len(texts):>14.1f}')
```

```text
        different trigrams words per text
  books                92%           38.2
   beam                               8.5
T = 0.2                14%           15.5
T = 0.5                62%           20.0
  T = 1                92%           37.4
  T = 2                98%           68.1
p = 0.5                63%           20.5
p = 0.9                90%           32.6
```

</Run>

* The lower the setting, the more the texts repeat themselves. At `T = 0.2`, only one of seven trigrams is new.
* `T = 1` and `p = 0.9` come close to the books. At `T = 1`, this is no surprise, because the probabilities were counted in the same books.
* Beam search writes only 8.5 words per text, because it compares whole texts, and short ones are more probable. Sampling chooses one word at a time, so at `T = 1` and `p = 0.9`, its texts are about as long as the paragraphs of the books. Lower settings make them shorter, and `T = 2` makes them much longer.

[Holtzman et al.](https://arxiv.org/abs/1904.09751), who introduced top-p, found the same repetition with a neural language model: temperatures below 0.9 made its texts repeat themselves much more often. With top-p at its usual values of 0.9 or more, they were much closer to texts written by people.

A random choice can be right for a story, but some texts must follow a form exactly, such as a date or a JSON object. Even a small chance of a wrong character is then too high. [Constrained Decoding](constrained-decoding) removes it.

<Quiz hw="hw4" id="Q7">

**Q7** (0.3 pts): In the last run, the texts written at `T = 1` repeat themselves as rarely as the books, but nobody would mistake them for a book by Baum. What does this number not measure, and how would you measure it?

</Quiz>

## References

1. Source: [src/sampling.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/sampling.py).
2. [The Curious Case of Neural Text Degeneration](https://arxiv.org/abs/1904.09751), Holtzman et al., ICLR, 2020.
3. [Random number generators](https://docs.python.org/3/library/random.html#random.Random), Python documentation.
