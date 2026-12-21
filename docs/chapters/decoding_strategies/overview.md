---
title: "Decoding Strategies: Overview"
sidebar_label: Overview
---

# Decoding Strategies

A [language model](/chapters/language_models/overview) estimates the probability of every possible next token. It does not say which one to write. A **decoding strategy** is the method that turns those probabilities into text.

The same model can produce repetitive, careful, or surprising text depending on how it is decoded. This applies to any language model, from the bigram models of the previous chapter to the large language models that you use through an API.

## Contents

* [Greedy and Beam Search](search)
* [Sampling](sampling)
* [Homework](homework)

:::info
All examples in this chapter use the bigram model from [N-gram Models](/chapters/language_models/n-gram-models), estimated from [dat/chronicles_of_narnia.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/chronicles_of_narnia.txt), without smoothing. The source is [decoding_strategies.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/decoding_strategies.py).
:::
