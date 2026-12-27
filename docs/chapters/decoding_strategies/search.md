---
title: Greedy and Beam Search
---

# Greedy and Beam Search

**Search** strategies look for a sequence with a high probability. They always produce the same output for the same input.

:::info
All examples in this chapter use the bigram model from [N-gram Models](/chapters/language_models/n-gram-models), estimated from [dat/chronicles_of_narnia.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/chronicles_of_narnia.txt), without smoothing. The source is [decoding_strategies.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/decoding_strategies.py).
:::

## Greedy Search

**Greedy search** takes the most probable next word at every step:

```python showLineNumbers
def greedy_search(bigrams: Bigram, word: str, length: int) -> list[str]:
    sequence = [word]

    while len(sequence) < length and sequence[-1] in bigrams:
        probs = bigrams[sequence[-1]]
        sequence.append(max(probs, key=probs.get))

    return sequence
```

* L4: Stop at the requested length, or when the last word has never been followed by another word.
* L6: Choose the word with the highest probability.

```python showLineNumbers title="Run"
bigrams = bigram_estimation('dat/chronicles_of_narnia.txt')
print(' '.join(greedy_search(bigrams, 'I', 20)))
```

```text title="Output"
I 'm not to the same . " said the same . " said the same . " said the
```

The output falls into a loop. Once greedy search returns to a word it has used, a bigram model makes the same choices again.

:::warning
**Q1**: Why does greedy search loop with a bigram model? Would a model that looks at more previous words avoid the problem?
:::

## Beam Search

The most probable word now may not lead to the most probable sequence. Checking every possible sequence is far too expensive, since the number of sequences grows exponentially with their length. **Beam search** keeps only the `k` best partial sequences, called the **beam**, and extends all of them at each step:

```python showLineNumbers
def beam_search(bigrams: Bigram, word: str, length: int, k: int = 5) -> list[tuple[list[str], float]]:
    beams = [([word], 0.0)]

    for _ in range(length - 1):
        candidates = [(sequence + [curr], score + math.log(prob))
                      for sequence, score in beams
                      for curr, prob in bigrams.get(sequence[-1], dict()).items()]
        if not candidates:
            break
        beams = sorted(candidates, key=lambda x: x[1], reverse=True)[:k]

    return beams
```

* L2: Each beam holds a sequence and its score, which is a **log probability**. Adding logarithms avoids multiplying many small numbers.
* L5-7: Extend every sequence in the beam with every possible next word.
* L8-9: Stop if no sequence can be extended.
* L10: Keep the `k` sequences with the highest scores.

```python showLineNumbers title="Run"
for sequence, score in beam_search(bigrams, 'I', 10, k=3):
    print(f'{score:.4f}', ' '.join(sequence))
```

```text title="Output"
-15.4018 I do n't know , " said Lucy . "
-16.7768 I do n't know , " said , " said
-17.3422 I do n't know , " said Lucy , "
```

Greedy search begins with "I 'm" because "'m" is the most probable word after "I". Beam search finds "I do n't know", whose first step is less probable but whose sequence is more probable.

:::warning
**Q2**: What happens to beam search when `k` is 1? What happens as `k` grows very large?
:::

## References

1. Source: [decoding_strategies.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/decoding_strategies.py).
2. [N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), Speech and Language Processing (3rd ed. draft), Jurafsky and Martin.
