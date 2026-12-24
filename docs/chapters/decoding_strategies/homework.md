---
title: "HW4: Decoding Strategies"
sidebar_label: Homework
points:
  quiz: 3
  programming: 6
  total: 9
---

# Homework

This homework is due on Monday, March 29, 2027, at 2:30 PM.

Your task is to generate text from your bigram model with three decoding strategies and compare them. Create a [**main.py**](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw4/main.py) file in the [assignments/hw4/](https://github.com/emory-courses/nlp-essentials/tree/main/assignments/hw4) directory. All functions use `bigram_model()` from your [Language Models homework](/chapters/language_models/homework).

Each function takes a bigram model, an initial word, and a sequence length, and returns a tuple of:

* The list of tokens in the sequence.
* The log-likelihood of the sequence under the bigram model, using the natural logarithm (`math.log()`).

## Task 1: Greedy Generation

Define `sequence_generator()`. The sequence must satisfy the following:

* It has exactly the specified number of tokens.
* Not more than 20% of the tokens are punctuation. Use the floor of 20% (e.g., at most $$\mathrm{floor}(21 / 5) = 4$$ punctuation tokens for a length of 21).
* Excluding punctuation, there are no redundant tokens.

Use a greedy approach: choose the most probable next word; if it breaks a condition, choose the next most probable one, and so on.

## Task 2: Beam Search

Define `beam_search_generator()`, which also takes the beam size. It returns the most probable sequence found by beam search, under the same three conditions.

## Task 3: Sampling

Define `sampling_generator()`, which also takes `temperature`, `top_p`, and a random `seed`. The same arguments must always produce the same sequence. The conditions of Task 1 do not apply, and the returned log-likelihood is computed from the original probabilities.

## Extra Credit

Define `sequence_generator_plus()` that takes the same input parameters as `sequence_generator()` and generates sequences with higher probability and better semantic coherence.

## Submission

Commit and push the **main.py** file to your GitHub repository.

## Rubric

* Task 1: Greedy Generation (2 points)
* Task 2: Beam Search (2 points)
* Task 3: Sampling (2 points)
* Concept Quiz (3 points)
* Extra Credit (2 points)
