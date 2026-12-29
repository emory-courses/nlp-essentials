---
title: Greedy Search
status: done
---

# Greedy Search

A language model gives a probability for every word that could come next, but it does not write anything by itself. **Greedy search** is the simplest way to turn these probabilities into text: at every step, it takes the most probable word.

## Generation Loop

Text is generated in a loop: look up the probabilities after the last words, choose one word, append it, and repeat. The function `greedy_search()` runs this loop with a [trigram model](trigram-model#estimation):

```python showLineNumbers
from src.trigram_model import Pair, Trigram

def greedy_search(trigrams: Trigram, start: Pair, length: int) -> list[Pair]:
    sequence = [start]
    while len(sequence) < length and sequence[-1] in trigrams:
        probs = trigrams[sequence[-1]]
        sequence.append(max(probs, key=probs.get))
    return sequence
```

* L3: `trigrams` is the result of `trigram_estimation()`, `start` holds the first two words, and `length` is the largest number of pairs in the text. The function returns the pairs, with the first one included.
* L5: Stop at the requested length, or when nothing has ever followed the last pair. This is always the case after [`END`](trigram-model#end-of-text), so the loop also stops when the model ends the text.
* L7: `key=probs.get` makes `max()` compare the pairs by their probabilities.

:::info
LLM APIs have a parameter like `length` too, such as [`max_output_tokens`](../large_language_models/reasoning#token-limit) in the OpenAI API. It only sets a limit, so an answer that reaches it may be cut off.
:::

Let us train the model on the first six Oz books, and start from four different pairs of words:

<Run>

```python
from src.ngram_models import BOOKS, read_paragraphs
from src.trigram_model import add_boundaries, join_pairs, trigram_estimation

training = add_boundaries(read_paragraphs(BOOKS[:6]))
trigrams = trigram_estimation(training)
for start in [('So', 'Dorothy'), ('The', 'boy'), ('They', 'were'), ('The', 'Scarecrow')]:
    print(join_pairs(greedy_search(trigrams, start, 20)))
```

```text
So Dorothy ran to the Emerald City . " [END]
The boy was entirely ruined . [END]
They were all made of wood , and the Tin Woodman , " said the Scarecrow , " said the Scarecrow
The Scarecrow and the Tin Woodman , " said the Scarecrow , " said the Scarecrow , " said the Scarecrow
```

</Run>

* The first two texts stop by themselves, because `END` is the most probable choice at that point. Both read like sentences from the books, but the first one ends with a quotation mark that was never opened. The model cannot notice this, because it only sees the last two words.
* The other two begin well, but then repeat the same phrase until the length is reached.

## Repetition

To see where the loop comes from, follow the most probable word after each pair of the phrase:

<Run>

```python
from src.ngram_models import top

phrase = [('"', 'said'), ('said', 'the'), ('the', 'Scarecrow'), ('Scarecrow', ','), (',', '"')]
for start in phrase:
    (_, word), prob = top(trigrams[start], 1)[0]
    print(f"{' '.join(start):>13} -> {word:<9} {prob:.2f}")
```

```text
       " said -> the       0.50
     said the -> Scarecrow 0.15
the Scarecrow -> ,         0.28
  Scarecrow , -> "         0.18
          , " -> said      0.31
```

</Run>

* The last arrow leads back to the first pair. The model gives the same probabilities whenever it sees the same two words, so greedy search takes the same word again.
* Most of these choices are far from certain. "_Scarecrow_" follows "_said the_" in only 15% of the cases, but it is still ahead of all other words, and greedy search never considers any of them.

Every text that reaches one of these pairs is caught. To see how often this happens, the next run starts from every 100th pair of the model, and looks at the last pair of each text:

<Run>

```python
from src.trigram_model import END

starts = list(trigrams)[::100]
last = [greedy_search(trigrams, start, 100)[-1] for start in starts]
print(f'beginnings:    {len(starts)}')
print(f'in the phrase: {sum(pair in phrase for pair in last) / len(last):.0%}')
print(f'complete:      {sum(pair[1] == END for pair in last) / len(last):.0%}')
```

```text
beginnings:    940
in the phrase: 51%
complete:      48%
```

</Run>

* `list(trigrams)` gives the keys of the dictionary, which are all pairs that the model can start from. The slice `[::100]` takes the first one and then every 100th after it, because running greedy search from all of them would take much longer.
* `last` has the last pair of each text. If it is in `phrase`, the text was caught in the loop. If its second word is `END`, the text is complete.

In 51% of the texts, greedy search repeats this one phrase until the length is reached. Another 48% stop by themselves with `END`. The remaining 1% are caught in other loops, such as a row of dashes.
In spite of the loops, greedy search has one useful property: as long as the probabilities are the same, it always gives the same output for the same input. A result can therefore be repeated and checked.

Greedy search looks at one word at a time. A word that is slightly less probable may be followed by much better ones, but greedy search never finds out. [Beam Search](beam-search) keeps more than one possibility open.

<Quiz hw="hw4" id="Q2">

**Q2** (0.2 pts): Suppose that we replace the trigram model with a 5-gram model, which looks at the last four words. Would greedy search still get caught in loops, and why or why not?

</Quiz>

## References

1. Source: [src/greedy_search.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/greedy_search.py).
2. [Transformers and Pretraining](https://web.stanford.edu/~jurafsky/slp3/7.pdf), Speech and Language Processing (3rd ed. draft), Jurafsky and Martin, 2026.
