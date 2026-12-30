---
title: Smoothing
status: done
---

# Smoothing

**Smoothing** moves a part of the probability from what a model has seen to what it has not. No probability is 0 afterwards, so a single unseen word or pair no longer makes a whole text impossible. The question is how much to move, and where to.

## Laplace Smoothing

**Laplace smoothing**, also called add-one smoothing, pretends that every word was seen once more than it was. For a unigram model, this gives:

$$
P(w_i) = \frac{\#(w_i) + 1}{\sum_{w_k \in V} \#(w_k) + |V|}
$$

The denominator grows by $|V|$, the size of the vocabulary, because each of its words gets one more count. The probabilities therefore still sum to 1.

Words outside the vocabulary need a probability too. We add one entry to the vocabulary, `[UNKNOWN]`, which stands for all words that are not in the training text. Its count is 0, so it gets a count of 1 like any other word that was never seen. The function `unigram_smoothing()` estimates the smoothed probabilities:

```python showLineNumbers
from src.ngram_models import Unigram, unigram_count

UNKNOWN = '[UNKNOWN]'

def unigram_smoothing(paragraphs: list[list[str]]) -> Unigram:
    counts = unigram_count(paragraphs)
    counts[UNKNOWN] = 0
    total = counts.total() + len(counts)
    return {word: (count + 1) / total for word, count in counts.items()}
```

* L5: `paragraphs` is the training text. The function returns the smoothed probability of every word in it, and of `UNKNOWN`.
* L8: `len(counts)` is $|V|$, which includes `UNKNOWN`.

The function `smoothed_unigram()` looks up a word:

```python showLineNumbers
def smoothed_unigram(unigrams: Unigram, word: str) -> float:
    return unigrams.get(word, unigrams[UNKNOWN])
```

* L1: `unigrams` is the result of `unigram_smoothing()`. The function returns the probability of `word`, or that of `UNKNOWN` if the word is not in the vocabulary.

<Run>

```python
from src.ngram_models import BOOKS, read_paragraphs, unigram_estimation

training = read_paragraphs(BOOKS[:6])
before, after = unigram_estimation(training), unigram_smoothing(training)
for word in ['Dorothy', 'Polychrome', 'wonderingly', 'Quox']:
    print(f'{word:>11}: {before.get(word, 0):.7f} -> {smoothed_unigram(after, word):.7f}')
```

```text
    Dorothy: 0.0053783 -> 0.0052056
 Polychrome: 0.0001540 -> 0.0001520
wonderingly: 0.0000503 -> 0.0000517
       Quox: 0.0000000 -> 0.0000030
```

</Run>

The unknown word "_Quox_", a dragon who first appears in Tik-Tok of Oz, now has a small probability. The other words have hardly changed, because the training text has about 320,000 words, and smoothing adds only about 11,000 counts. Frequent words lose a little, while a rare word such as "_wonderingly_", which appears 16 times, gains a little, because one more count matters more for it.

## Smoothed Bigrams

Laplace smoothing works the same way for bigrams. Every word of the vocabulary is counted once more after every previous word:

$$
P(w_i|w_{i-1}) = \frac{\#(w_{i-1},w_i) + 1}{\sum_{w_k \in V} \#(w_{i-1},w_k) + |V|}
$$

The function `bigram_smoothing()` estimates these probabilities:

```python showLineNumbers
from src.ngram_models import Bigram, bigram_count

def bigram_smoothing(paragraphs: list[list[str]]) -> Bigram:
    counts = bigram_count(paragraphs)
    vocab = {curr for counter in counts.values() for curr in counter} | {UNKNOWN}
    bigrams = {UNKNOWN: {UNKNOWN: 1 / len(vocab)}}
    for prev, counter in counts.items():
        total = counter.total() + len(vocab)
        bigrams[prev] = {curr: (count + 1) / total for curr, count in counter.items()}
        bigrams[prev][UNKNOWN] = 1 / total
    return bigrams
```

* L3: `paragraphs` is the training text with `INIT`, from [`add_init()`](sequence-probability#initial-words). The function returns the probabilities of the words that follow each previous word.
* L5: Every word that follows another one is in the vocabulary. Because of `INIT`, this includes the first word of each paragraph. `|` joins two sets.
* L6: After an unknown previous word, all counts are 0, so every word gets the same probability, $1/|V|$.
* L10: All words that never followed `prev` have the same probability, so it is stored only once, under `UNKNOWN`.

The function `smoothed_bigram()` looks up a pair:

```python showLineNumbers
def smoothed_bigram(bigrams: Bigram, prev: str, curr: str) -> float:
    probs = bigrams.get(prev, bigrams[UNKNOWN])
    return probs.get(curr, probs[UNKNOWN])
```

* L1: `bigrams` is the result of `bigram_smoothing()`. The function returns the probability of `curr` after `prev`.
* L2-3: Use `UNKNOWN` for a previous word that was never seen, and for a current word that never followed it.

Let us compare the probabilities before and after smoothing for two pairs that are in the training text, and for two that are not:

<Run>

```python
from src.ngram_models import bigram_estimation
from src.sequence_probability import add_init

unsmoothed, smoothed = bigram_estimation(add_init(training)), bigram_smoothing(add_init(training))
pairs = [('said', 'the'), ('said', 'Dorothy'), ('Polychrome', 'looked'), ('Quox', 'looked')]
for prev, curr in pairs:
    label = f'P({curr} | {prev})'
    print(f'{label:>22}: {unsmoothed.get(prev, {}).get(curr, 0):.5f} -> {smoothed_bigram(smoothed, prev, curr):.5f}')
```

```text
         P(the | said): 0.36512 -> 0.05489
     P(Dorothy | said): 0.13119 -> 0.01977
P(looked | Polychrome): 0.00000 -> 0.00009
      P(looked | Quox): 0.00000 -> 0.00009
```

</Run>

No pair has a probability of 0 anymore, but the pairs that the model knew well have lost most of theirs. The next run adds up the probabilities of all words after "_said_", then only those of the words that really followed it:

<Run>

```python
total = sum(smoothed_bigram(smoothed, 'said', word) for word in after)
seen = sum(smoothed_bigram(smoothed, 'said', curr) for curr in unsmoothed['said'])
print(f' all words after "said": {total:.4f}')
print(f'      seen after "said": {seen:.4f}')
print(f'never seen after "said": {total - seen:.4f}')
```

```text
 all words after "said": 1.0000
      seen after "said": 0.1574
never seen after "said": 0.8426
```

</Run>

* The probabilities sum to 1, as they must.
* "_said_" appears about 1,900 times in the books, and is followed by only 92 different words. Laplace smoothing adds a count for each of the 10,746 words of the vocabulary, so the added counts are far more than the real ones, and 84% of the probability goes to pairs that were never seen. This is far too much: in Tik-Tok of Oz, only 43% of the words after "_said_" (144 of 336) had never followed it in the training books.

<Quiz hw="hw3" id="Q7">

**Q7** (0.2 pts): "_Polychrome looked_" and "_the the_" both have a count of 0 in the training books. Are they unseen for the same reason? What can a smoothing method that only sees the counts do about it?

</Quiz>

## Interpolation

Laplace smoothing gives the same probability to every word that never followed "_Polychrome_", whether it is a common word such as "_at_" or a rare one such as "_carpet_". The unigram model knows the difference. **Interpolation** mixes the two models, with a weight $\lambda$ between 0 and 1:

$$
P(w_i|w_{i-1}) = \lambda \cdot P_\text{bigram}(w_i|w_{i-1}) + (1 - \lambda) \cdot P_\text{unigram}(w_i)
$$

The bigram probabilities are the ones without smoothing. Only the unigram model is smoothed, so that no result is 0. The function `interpolated_bigram()` calculates the mix:

```python showLineNumbers
def interpolated_bigram(bigrams: Bigram, unigrams: Unigram, prev: str, curr: str, weight: float = 0.5) -> float:
    unigram = smoothed_unigram(unigrams, curr)
    if prev not in bigrams: return unigram
    return weight * bigrams[prev].get(curr, 0) + (1 - weight) * unigram
```

* L1: `bigrams` is the result of `bigram_estimation()`, `unigrams` is the result of `unigram_smoothing()`, and `weight` is $\lambda$. The function returns the probability of `curr` after `prev`.
* L3: If the previous word was never seen, the bigram model knows nothing, so the unigram model decides alone.

<Run>

```python
for prev, curr in pairs:
    label = f'P({curr} | {prev})'
    print(f'{label:>22}: {interpolated_bigram(unsmoothed, after, prev, curr):.5f}')
```

```text
         P(the | said): 0.20823
     P(Dorothy | said): 0.06820
P(looked | Polychrome): 0.00039
      P(looked | Quox): 0.00078
```

</Run>

The pairs after "_said_" keep about half of their probability instead of a seventh, and both unseen pairs get more than with Laplace smoothing. The probability of "_looked_" is twice as high after "_Quox_" as after "_Polychrome_", because the unigram probability counts fully after an unknown word, but only half after a known one.

The next run adds up the probabilities after "_said_" again, this time with interpolation:

<Run>

```python
total = sum(interpolated_bigram(unsmoothed, after, 'said', word) for word in after)
seen = sum(interpolated_bigram(unsmoothed, after, 'said', curr) for curr in unsmoothed['said'])
print(f' all words after "said": {total:.4f}')
print(f'      seen after "said": {seen:.4f}')
print(f'never seen after "said": {total - seen:.4f}')
```

```text
 all words after "said": 1.0000
      seen after "said": 0.7123
never seen after "said": 0.2877
```

</Run>

The sum is still 1, but the words that never followed "_said_" now get 29% of the probability instead of 84%.

Interpolation also treats these words differently from each other. The next run compares the two methods for the words "_at_" and "_carpet_":

<Run>

```python
print(f"{'':>22}  {'Laplace':>7}  {'interpolation':>13}")
for curr in ['at', 'carpet']:
    label = f'P({curr} | Polychrome)'
    print(f"{label:>22}: {smoothed_bigram(smoothed, 'Polychrome', curr):.5f}  {interpolated_bigram(unsmoothed, after, 'Polychrome', curr):>13.5f}")
```

```text
                        Laplace  interpolation
    P(at | Polychrome): 0.00009        0.00203
P(carpet | Polychrome): 0.00009        0.00003
```

</Run>

With interpolation, the common word is far more likely than the rare one, although neither ever followed "_Polychrome_". The same idea works for longer contexts: a trigram model can be mixed with a bigram model, which is mixed with a unigram model.

The results of interpolation look more reasonable, but that is only an impression from a few pairs, and we chose the weight of 0.5 without any reason. [Entropy and Perplexity](entropy-and-perplexity) measures how well a model predicts a whole text, so that models can be compared.

<Quiz hw="hw3" id="Q8">

**Q8** (0.3 pts): We used the same weight for every previous word. For which previous words would you give the bigram model a higher weight, and for which a lower one, and why?

</Quiz>

## References

1. Source: [src/smoothing.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/smoothing.py).
2. [N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), Speech and Language Processing (3rd ed. draft), Jurafsky and Martin, 2026.
3. [Additive smoothing](https://en.wikipedia.org/wiki/Additive_smoothing), Wikipedia.
