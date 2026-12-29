---
title: Trigram Model
status: done
---

# Trigram Model

A **trigram model** predicts the next word from the last two. In [Language Models](/chapters/language_models/overview), one word of context was enough to show how a model reads a text that people have written. In this chapter, models write texts of their own, which is harder: every word that they write becomes part of the context for the next one, so a weak prediction also harms those that follow. One word of context is not enough for this.

## Context

A bigram model only knows the last word. The next run trains one on the first six Oz books ([dat/oz/](https://github.com/emory-courses/nlp-essentials/tree/main/dat/oz)), and prints the most probable words after two beginnings:

<Run>

```python
from src.ngram_models import BOOKS, bigram_estimation, read_paragraphs, top

training = read_paragraphs(BOOKS[:6])
bigrams = bigram_estimation(training)
starts = [('There', 'was'), ('Dorothy', 'was')]
for prev, curr in starts:
    print(f'after "{prev} {curr}":')
    for word, prob in top(bigrams[curr], 4): print(f'{word:>9} {prob:.2f}')
    print()
```

```text
after "There was":
        a 0.10
      the 0.06
      not 0.04
       so 0.03

after "Dorothy was":
        a 0.10
      the 0.06
      not 0.04
       so 0.03

```

</Run>

Both lists are the same, because both beginnings end with "_was_", and the model does not see the word before it. What fits after "_There was_" is not what fits after "_Dorothy was_".

## Estimation

A trigram model has a [longer context](../language_models/n-gram-models#longer-contexts), but it needs no new method. The function `trigram_estimation()` treats every pair of neighboring words as one item, and passes the pairs to [`bigram_estimation()`](../language_models/n-gram-models#bigram-models):

```python showLineNumbers
from typing import TypeAlias
from src.ngram_models import bigram_estimation

Pair: TypeAlias = tuple[str, str]
Trigram: TypeAlias = dict[Pair, dict[Pair, float]]

def trigram_estimation(paragraphs: list[list[str]]) -> Trigram:
    pairs = [list(zip(words, words[1:])) for words in paragraphs]
    return bigram_estimation(pairs)
```

* L7: `paragraphs` is the training text. The function returns the probabilities of the pairs that follow each pair.
* L8: For example, `['Dorothy', 'was', 'surprised']` becomes `[('Dorothy', 'was'), ('was', 'surprised')]`. Two neighboring pairs share a word, so predicting the next pair is the same as predicting the next word from the last two.

The same two beginnings now get different predictions:

<Run>

```python
trigrams = trigram_estimation(training)
for start in starts:
    print(f'after "{start[0]} {start[1]}":')
    for (_, word), prob in top(trigrams[start], 4): print(f'{word:>9} {prob:.2f}')
    print()
```

```text
after "There was":
       no 0.28
        a 0.25
    great 0.05
       an 0.05

after "Dorothy was":
        a 0.08
surprised 0.05
     much 0.05
delighted 0.03

```

</Run>

* "_There was_" is often followed by "_no_" or "_a_", and "_Dorothy was_" by words for how she feels, such as "_surprised_".
* After "_There was_", two words share more than half of the probability. After "_Dorothy was_", many words still fit, so none of them is likely, but those that fit her have moved to the top.

When a model reads a new text, unseen trigrams are a problem, which is why it needs [smoothing](../language_models/smoothing). When it writes, they are not: it only has to choose among the words that it has seen after the last two. The models of this chapter are therefore not smoothed.

A text that is written with this model is a sequence of pairs. The function `join_pairs()` turns it back into words:

```python showLineNumbers
def join_pairs(pairs: list[Pair]) -> str:
    return ' '.join([pairs[0][0]] + [curr for _, curr in pairs])
```

* L1: `pairs` is a sequence in which neighboring pairs share a word. The function returns the first word, followed by the second word of every pair.

## End of Text

A model that writes must also know when to stop. For this, the end of a text has to be something that it can predict, like a word. The function `add_boundaries()` marks the end of every paragraph with a special token, in addition to [`INIT`](../language_models/sequence-probability#initial-words) at the beginning:

```python showLineNumbers
from src.sequence_probability import INIT

END = '[END]'

def add_boundaries(paragraphs: list[list[str]]) -> list[list[str]]:
    return [[INIT] + words + [END] for words in paragraphs]
```

* L5: `paragraphs` is the training text. The function returns the same paragraphs, each with `INIT` before its first word and `END` after its last one.

A model trained on these paragraphs has a probability for `END` wherever a paragraph has ended:

<Run>

```python
bounded = trigram_estimation(add_boundaries(training))
for start in [('.', '"'), (',', '"')]:
    print(f"after '{start[0]} {start[1]}':")
    for (_, word), prob in top(bounded[start], 4): print(f'{word:>9} {prob:.2f}')
    print()
```

```text
after '. "':
    [END] 0.61
        I 0.07
      But 0.03
      You 0.02

after ', "':
     said 0.31
  replied 0.08
 answered 0.06
       he 0.05

```

</Run>

* After a period and a quotation mark, someone has finished speaking, and the paragraph often ends there.
* After a comma and a quotation mark, the sentence goes on, often with "_said_". A bigram model sees the same quotation mark in both cases, and cannot tell them apart.

LLMs stop in the same way. They are trained to write a [special token](../tokenization/tokenization-in-llms#special-tokens) when their answer is complete, and the system that runs them stops there.

The model is ready, but it only gives probabilities. [Greedy Search](greedy-search) uses them to write.

<Quiz hw="hw4" id="Q1">

**Q1** (0.2 pts): After a period and a quotation mark, our model ends the text with a probability of 0.61, whatever was written before. Give an example of a text that should not end there, although its last two words are the same. What would a model have to know to see this?

</Quiz>

## References

1. Source: [src/trigram_model.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/trigram_model.py).
2. [N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), Speech and Language Processing (3rd ed. draft), Jurafsky and Martin, 2026.
3. [OpenAI Harmony Response Format](https://developers.openai.com/cookbook/articles/openai-harmony), OpenAI documentation.
