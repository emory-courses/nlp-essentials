---
title: "HW3: Language Models"
sidebar_label: Homework
points:
  quiz: 3
  programming: 7
  total: 10
---

# Homework

## Task 1: Bigram Modeling

Your goal is to build a bigram model using (1) Laplace smoothing with [normalization](smoothing.md#normalization) and (2) [initial word probabilities](maximum-likelihood-estimation.md#initial-word-probability) by adding the artificial token $$w_0$$ at the beginning of every sentence.

### Implementation

1. Create a [**language\_models.py**](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw3/language_models.py) file in the [assignments/hw3/](https://github.com/emory-courses/nlp-essentials/tree/main/assignments/hw3) directory.
2. Define a function named `bigram_model()` that takes a file path pointing to the text file, and returns a dictionary of bigram probabilities estimated in the text file.
3. Use the following constants to indicate the unknown and initial probabilities:

```python
UNKNOWN = ''
INIT = '[INIT]'
```

### Notes

1. Test your model using [dat/chronicles\_of\_narnia.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/chronicles_of_narnia.txt).
2. Each line should be treated independently for bigram counting such that the `INIT` token should precede the first word of each line.
3. Use [smoothing with normalization](smoothing.md#normalization) such that all probabilities must sum to 1.0 for any given previous word.
4. Unknown word probabilities should be retrieved using the `UNKNOWN` key for both the previous word ($$w_{i-1}$$) and the current word ($$w_i$$).

## Task 2: Sequence Probability and Perplexity

Under [**language\_models.py**](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw3/language_models.py), define the following functions:

* `sequence_probability()` takes a bigram model (the result of Task 1) and a list of words, and returns the log-likelihood of the sequence using the natural logarithm (`math.log()`). Include the probability of the first word following the `INIT` token, and use the `UNKNOWN` probabilities for unseen words.
* `perplexity()` takes a bigram model and a file path, and returns the [perplexity](entropy-and-perplexity.md#perplexity) of the model on that file. Treat each line as an independent sequence, and normalize by the total number of words.

## Submission

Commit and push the **language\_models.py** file to your GitHub repository.

## Rubric

* Task 1: Bigram Modeling (5 points)
* Task 2: Sequence Probability and Perplexity (4.6 points)
* Concept Quiz (2.4 points)
