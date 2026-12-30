---
title: Sampling
status: done
---

# Sampling

import SamplingSliders from '@site/src/components/SamplingSliders';

**Sampling** chooses the next word at random, according to the probabilities of the model. A word with a probability of 0.3 is chosen in about 30% of the cases, so the same input can lead to a different text each time. The question is how much to leave to chance.

## Random Choice

To choose the next word, we need the words that can come next and their probabilities. The next run looks them up in the [trigram model](trigram-model) for a quotation mark and "_said_", and lets Python choose five times:

<Run>

```python
import random
from src.ngram_models import BOOKS, read_paragraphs, top
from src.trigram_model import add_boundaries, trigram_estimation

training = add_boundaries(read_paragraphs(BOOKS[:6]))
trigrams = trigram_estimation(training)
probs = trigrams['"', 'said']
print(f'{len(probs)} pairs, such as:')
for pair, prob in top(probs, 3): print(f'  {pair}: {prob:.3f}')

rng = random.Random(0)
print('5 choices:')
for pair in rng.choices(list(probs), weights=probs.values(), k=5): print(f'  {pair}')
```

```text
48 pairs, such as:
  ('said', 'the'): 0.499
  ('said', 'Dorothy'): 0.181
  ('said', 'he'): 0.052
5 choices:
  ('said', 'Ozma')
  ('said', 'Glinda')
  ('said', 'the')
  ('said', 'the')
  ('said', 'Dorothy')
```

</Run>

* `probs` is a dictionary. Its keys are the pairs that can come next, and its values are their probabilities, which add up to 1.
* [`top()`](../language_models/n-gram-models#unigram-models) returns the most probable pairs with their probabilities, here the first three.
* `random.Random(0)` creates a [random number generator](https://docs.python.org/3/library/random.html#random.Random). The 0 is its **seed**: with the same seed, the generator makes the same choices, so you get the same output as on this page.
* `choices()` chooses from the list in its first argument, here the pairs. `weights` has one number for each of them, in the same order: a pair with twice the weight is chosen twice as often, on average. `k` is the number of choices. Each choice is independent of the others, so the same pair can appear more than once.

Five choices are too few to see the probabilities. The next run makes 1,000, and checks whether each word is chosen as often as its probability says. For example, "_the_" has a probability of 0.499, so we expect it in about 499 of the 1,000 choices:

<Run>

```python
from collections import Counter

counts = Counter(rng.choices(list(probs), weights=probs.values(), k=1000))
print(f"{'':>7}  {'expected':>8}  {'actual':>6}")
for pair, prob in top(probs, 5): print(f'{pair[1]:>7}  {prob:>8.3f}  {counts[pair] / 1000:>6.3f}')
```

```text
         expected  actual
    the     0.499   0.507
Dorothy     0.181   0.174
     he     0.052   0.059
    Tip     0.032   0.032
 Button     0.022   0.020
```

</Run>

The `expected` column has the probability of each word, and the `actual` column how often it was chosen, divided by 1,000. The two are close: "_the_" was chosen 507 times. Greedy search would have taken "_the_" 1,000 times.

## Temperature

The **temperature** $T$ changes how much sampling prefers the probable words. Every probability is raised to the power of $1/T$, and the results are divided by their sum, so that they add up to 1 again:

$$
P_T(w_i) = \frac{P(w_i)^{1/T}}{\sum_{w_k \in V} P(w_k)^{1/T}}
$$

```python showLineNumbers
from src.trigram_model import Pair

def apply_temperature(probs: dict[Pair, float], temperature: float) -> dict[Pair, float]:
    weights = {pair: prob ** (1 / temperature) for pair, prob in probs.items()}
    total = sum(weights.values())
    return {pair: weight / total for pair, weight in weights.items()}
```

* L3: `probs` has the probabilities of the next pairs, whose second words are the possible next words, and `temperature` is $T$, a number above 0. The function returns the new probabilities.
* L4: `weights` has the top of the fraction for every pair.
* L5: `total` is the bottom of the fraction, the sum of all weights.
* L6: Dividing by `total` makes the new probabilities add up to 1.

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
* A lower temperature makes the probabilities more extreme: the highest one becomes even higher, and the low ones become even lower. At 0.2, "_the_" rises from 0.499 to 0.994, and "_Dorothy_" falls from 0.181 to 0.006. This is close to greedy search.
* A higher temperature does the opposite, and makes the probabilities more uniform, which means closer to each other. At 2, "_the_" falls from 0.499 to 0.162, and "_Ozma_" rises from 0.021 to 0.033.
* The formula needs a temperature above 0, because it divides by $T$. Many systems still accept a temperature of 0, and then simply take the most probable word, as greedy search does.

The name comes from physics, where particles move more randomly when it is hot.

<Quiz hw="hw4" id="Q5">

**Q5** (0.2 pts): You ask an LLM to write a short story several times, each time with a higher temperature. Some words change from story to story, but others are almost always the word that you would expect after the words before them. Give an example of each kind, and explain the difference with the probabilities of the next word.

</Quiz>

## Top-k and Top-p

The temperature changes the probabilities, but every word can still be chosen. Most of these words are very improbable, but there are many of them, so together they are chosen often, and a single strange word can ruin a sentence. Two methods therefore reduce the candidates for the next word before the choice. **Top-k** keeps only the `k` most probable words:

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

The sliders show what the temperature, top-k and top-p do to the probabilities of the next word, after four pairs of words. They are applied in this order:

<SamplingSliders />

All three make strange words less likely, but they treat the good words differently. Try three settings after the quotation mark and "_said_", and leave the other two sliders at their first values:

* **Temperature 0.5:** "_the_" rises to 0.864, and "_Dorothy_" falls to 0.113. All 48 words can still be chosen, but the text loses variety, because the most probable word wins most of the time.
* **Top-k 5:** Only 5 words are left. "_the_" rises to 0.635, but "_Dorothy_" rises too, to 0.230. "_the_" is still 2.8 times as probable as "_Dorothy_", as in the model, so the choice among the words that are left stays open.
* **Top-p 0.9:** Only 13 words are left, and "_the_" is again 2.8 times as probable as "_Dorothy_". The two methods differ only in how they decide how many words to keep.

The next run counts the words that remain after the same four pairs. For top-k, the table also shows how much of the probability the kept words had before:

<Run>

```python
print(f"{'':>11}  {'all words':>9}  {'top-k (k = 5)':>17}  {'top-p (p = 0.9)':>15}")
for start in [('the', 'Emerald'), ('looked', 'at'), ('"', 'said'), ('of', 'the')]:
    after = trigrams[start]
    covered = sum(after[pair] for pair in top_k(after, 5))
    print(f"{' '.join(start):>11}  {len(after):>9}  {len(top_k(after, 5)):>10} ({covered:>4.0%})  {len(top_p(after, 0.9)):>15}")
```

```text
             all words      top-k (k = 5)  top-p (p = 0.9)
the Emerald          2           2 (100%)                1
  looked at         17           5 ( 71%)                9
     " said         48           5 ( 79%)               13
     of the        657           5 ( 10%)              476
```

</Run>

<Quiz hw="hw4" id="Q6">

**Q6** (0.2 pts): Use the table above to explain where top-k with a fixed `k` keeps too few words, and where it can keep too many. How does top-p deal with both?

</Quiz>

## Text Quality

The function `sample()` puts everything together. It is the loop of `greedy_search()`, but with a random choice:

```python showLineNumbers
from src.trigram_model import Trigram

def sample(trigrams: Trigram, start: Pair, length: int, rng: random.Random, temperature: float = 1.0, k: int | None = None, p: float = 1.0) -> list[Pair]:
    sequence = [start]
    while len(sequence) < length and sequence[-1] in trigrams:
        probs = apply_temperature(trigrams[sequence[-1]], temperature)
        if k is not None: probs = top_k(probs, k)
        probs = top_p(probs, p)
        sequence.append(rng.choices(list(probs), weights=probs.values())[0])
    return sequence
```

* L3: `rng` is a random number generator. The other parameters are those of [`greedy_search()`](greedy-search#generation-loop) and of the functions above. The function returns the pairs that were written, with the first one included.
* L6: The temperature is applied first, as in the sliders. A temperature of 1 leaves the probabilities as they are.
* L7: Top-k comes next. By default, `k` is `None`, and this step is skipped.
* L8: Top-p comes last. With a `p` of 1, it keeps all words.
* L9: `choices()` returns a list, here with one pair.

The same setting can lead to different texts. The next run continues the same two words as in [Beam Search](beam-search#beam) three times with a low temperature, and three times with a high one:

<Run>

```python
from src.trigram_model import join_pairs

for temperature in [0.2, 2.0]:
    print(f'T = {temperature}:')
    for seed in range(3): print(' ', join_pairs(sample(trigrams, ('When', 'they'), 15, random.Random(seed), temperature)))
    print()
```

```text
T = 0.2:
  When they came to the Emerald City . " [END]
  When they were so thick that it was a very good job of it . "
  When they came to the Emerald City . " [END]

T = 2.0:
  When they passed . [END]
  When they were too short ? " inquired Omby Amby , " Tip looked at the
  When they arrived there both Uncle Henry borrowed some money , they lifted him tenderly in

```

</Run>

* The three texts of a temperature are written with the same probabilities. Only the seed differs, so other words are chosen.
* At $T = 0.2$, two of the three texts are the same, because few words have a real chance. At $T = 2$, all three are different, but their words fit together less well.

A few texts say little about a random choice. The function `different_trigrams()` measures many texts by the share of trigrams that are different, which falls when the texts repeat themselves:

```python showLineNumbers
from src.ngram_models import get_ngrams

def different_trigrams(texts: list[list[Pair]]) -> float:
    ngrams = get_ngrams(texts, 2)[:5000]
    return len(set(ngrams)) / len(ngrams)
```

* L3: `texts` are sequences of pairs, as `sample()` returns them. The function returns the share of different trigrams.
* L4: Two neighboring pairs share a word, so they are one trigram. Each setting generates a different number of trigrams, so only the first 5,000 of each are compared, to be fair.

The next run takes 1,000 random paragraphs of the books, and writes 1,000 texts with each of eight settings that begin with the same first words as these paragraphs. Each setting is a temperature, a value of top-k and a value of top-p, and only one of them is changed at a time:

<Run>

```python
settings = {
    'T = 0.2': (0.2, None, 1.0), 'T = 0.5': (0.5, None, 1.0), 'T = 1': (1.0, None, 1.0), 'T = 2': (2.0, None, 1.0),
    'k = 5': (1.0, 5, 1.0), 'k = 50': (1.0, 50, 1.0),
    'p = 0.5': (1.0, None, 0.5), 'p = 0.9': (1.0, None, 0.9)
}
books = [list(zip(words, words[1:])) for words in random.Random(0).sample(training, 1000)]
results = {'books': books}
for name, (temperature, k, p) in settings.items():
    rng = random.Random(0)
    results[name] = [sample(trigrams, book[0], 300, rng, temperature, k, p) for book in books]

print(f"{'':>7}  {'different trigrams':>18}  {'words per text':>14}")
for name, texts in results.items():
    print(f'{name:>7}  {different_trigrams(texts):>18.0%}  {sum(len(text) - 1 for text in texts) / len(texts):>14.1f}')
```

```text
         different trigrams  words per text
  books                 92%            38.2
T = 0.2                 14%            15.5
T = 0.5                 62%            20.0
  T = 1                 92%            37.4
  T = 2                 98%            68.1
  k = 5                 59%            24.8
 k = 50                 91%            35.8
p = 0.5                 59%            19.9
p = 0.9                 90%            32.5
```

</Run>

* The lower the setting, the more the texts repeat themselves. At $T = 0.2$, there is only one different trigram for every seven that are written.
* $T = 1$, $k = 50$ and $p = 0.9$ come close to the books. At $T = 1$, this is no surprise, because the probabilities were counted in the same books.
* [Beam search](beam-search#limits) prefers short texts, because it compares whole texts by their probability. Sampling chooses `END` like any other word, as often as its probability says. This probability comes from the books, so with the same three settings, the texts are almost as long as their paragraphs. At $T = 2$, `END` is chosen less often where it is the most probable word, and the texts become much longer. Lower settings make them shorter.

:::info
[Holtzman et al.](https://arxiv.org/abs/1904.09751), who introduced top-p, found the same repetition with a neural language model: temperatures below 0.9 made its texts repeat themselves much more often. With top-p at its usual values of 0.9 or more, they were much closer to texts written by people.
:::

A random choice can be right for a story, but some texts must follow a form exactly, such as a date or a JSON object. Even a small chance of a wrong character is then too high. [Constrained Decoding](constrained-decoding) removes it.

<Quiz hw="hw4" id="Q7">

**Q7** (0.3 pts): In the last run, the texts written at $T = 1$ have as many different trigrams as the books (92%), but nobody would mistake them for a book by Baum. What does the share of different trigrams not tell us about a text, and how would you measure that?

</Quiz>

## References

1. Source: [src/sampling.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/sampling.py).
2. [The Curious Case of Neural Text Degeneration](https://arxiv.org/abs/1904.09751), Holtzman et al., ICLR, 2020.
3. [Random number generators](https://docs.python.org/3/library/random.html#random.Random), Python documentation.
