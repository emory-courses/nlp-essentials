---
title: Evaluation
---

# Evaluation

A few impressive answers do not show that a system works. **Evaluation** measures how well it performs on many examples whose correct answers are known.

## Development and Test Sets

* A **development set** is used while you improve your system, such as when you compare prompts.
* A **test set** is used once, at the end, to estimate performance on new data.
* A **training set** provides examples to learn from, such as the examples in a few-shot prompt.

If you keep adjusting a prompt until it does well on the test set, the score no longer tells you how it will do on new data.

## Accuracy

**Accuracy** is the fraction of examples that are answered correctly:

$$
\mathrm{accuracy} = \frac{\textrm{number of correct predictions}}{\textrm{number of examples}}
$$

```python showLineNumbers
def accuracy(gold: list[int], pred: list[int]) -> float:
    return sum(g == p for g, p in zip(gold, pred)) / len(gold)
```

A score means little without a **baseline** to compare it with. A common one is to always predict the most frequent label.

## Error Analysis

Accuracy tells you how often a system is wrong, not why. A **confusion matrix** counts, for each correct label, which labels were predicted:

```python showLineNumbers
from collections import Counter

def confusion_matrix(gold: list[int], pred: list[int]) -> Counter:
    return Counter(zip(gold, pred))
```

Then read the mistakes. Are they between neighboring labels? Do they involve sarcasm or negation? Is the correct answer itself debatable?

## Cost and Variation

* Record the number of tokens, and so the cost, along with the accuracy.
* On a small set, a few examples change the score noticeably: with 100 examples, each one is worth 1 point.
* The same prompt can give different answers on different runs.

<Quiz topic="large_language_models" id="Q12">

**Q12**: Prompt A scores 62% and prompt B scores 64% on 100 examples. Can you conclude that B is better? What would you do to find out?

</Quiz>

## Where This Goes Next

Later chapters build systems for tasks like this one from the ground up. Keep your scores: they are the numbers to compare against, in particular for the sentiment analyzer in [Vector Space Models](/chapters/vector_space_models/homework).
