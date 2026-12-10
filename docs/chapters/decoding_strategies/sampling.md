---
title: Sampling
---

# Sampling

**Sampling** chooses the next word at random according to its probability. A word with probability 0.3 is chosen about 30% of the time, so the same input can produce different outputs. This is what makes the answers of LLMs vary.

## Temperature

**Temperature** reshapes the probabilities before sampling. Each probability is raised to the power of $$1/T$$, and the results are normalized so that they sum to 1:

$$
P_T(w_i) = \frac{P(w_i)^{1/T}}{\sum_{\forall k} P(w_k)^{1/T}}
$$

```python showLineNumbers
def apply_temperature(probs: Unigram, temperature: float) -> Unigram:
    top = max(probs.values())
    weights = {word: (prob / top) ** (1 / temperature) for word, prob in probs.items()}
    total = sum(weights.values())
    return {word: weight / total for word, weight in weights.items()}
```

* L2-3: Divide by the highest probability first, so that a low temperature does not round every weight to zero.

For three words with probabilities 0.6, 0.3, and 0.1:

| Temperature | First | Second | Third |
|:---:|---:|---:|---:|
| 0.5 | 0.78 | 0.20 | 0.02 |
| 1.0 | 0.60 | 0.30 | 0.10 |
| 2.0 | 0.47 | 0.33 | 0.19 |

A temperature below 1 favors the likely words, and one near 0 behaves like greedy search. A temperature above 1 gives unlikely words more of a chance.

## Top-k and Top-p

A vocabulary has many words with very small probabilities. Each is unlikely, but together they are chosen often enough to derail a sentence. Two methods remove them before sampling:

* **Top-k** keeps the `k` most probable words.
* **Top-p**, or **nucleus sampling**, keeps the smallest set of the most probable words whose probabilities add up to at least `p`.

```python showLineNumbers
def top_k(probs: Unigram, k: int) -> Unigram:
    kept = sorted(probs.items(), key=lambda x: x[1], reverse=True)[:k]
    total = sum(prob for _, prob in kept)
    return {word: prob / total for word, prob in kept}


def top_p(probs: Unigram, p: float) -> Unigram:
    kept, total = list(), 0.0

    for word, prob in sorted(probs.items(), key=lambda x: x[1], reverse=True):
        kept.append((word, prob))
        total += prob
        if total >= p:
            break

    return {word: prob / total for word, prob in kept}
```

## Generating Text

```python showLineNumbers
def sample(bigrams: Bigram, word: str, length: int, temperature: float = 1.0, p: float = 1.0,
           seed: int | None = None) -> list[str]:
    rng = random.Random(seed)
    sequence = [word]

    while len(sequence) < length and sequence[-1] in bigrams:
        probs = top_p(apply_temperature(bigrams[sequence[-1]], temperature), p)
        sequence.append(rng.choices(list(probs), weights=list(probs.values()))[0])

    return sequence
```

* L3: A fixed seed makes the random choices repeatable.
* L7: Reshape the probabilities with temperature, then keep the nucleus.
* L8: Choose one word according to the remaining probabilities.

```python showLineNumbers title="Run"
for temperature in [0.5, 1.0, 1.5]:
    print(temperature, ' '.join(sample(bigrams, 'I', 20, temperature=temperature, seed=0)))
```

```text title="Output"
0.5 I say . " said the Lion 's the end of a good deal , " said Susan said Peter
1.0 I bet she did n't look like any moment a pity there . " Aslan ? " called Wild Fresney
1.5 I stay a lie in Archenland from Bulgy Bears . " Row , Sire . " Yes indeed I grant
```

:::warning
**Q3**: Which temperature would you use to extract a date from a document, and which to suggest names for a character? Why?
:::

:::warning
**Q4**: How does top-p behave differently from top-k when one word is far more probable than the others?
:::

## Decoding in LLMs

LLMs generally sample, and some APIs let you set `temperature` and `top_p`. Several recent reasoning models do not accept these parameters. Hosted models can also vary slightly even with very low randomness, because of how requests are computed in parallel.

:::warning
**Q5**: Why is beam search used in machine translation but rarely in chat applications?
:::

## References

1. Source: [decoding_strategies.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/decoding_strategies.py).
2. [The Curious Case of Neural Text Degeneration](https://arxiv.org/abs/1904.09751), Holtzman et al., ICLR 2020.
