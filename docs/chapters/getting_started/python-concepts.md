---
title: Python Concepts
status: done
---

# Python Concepts

This page lists the Python concepts beyond the basics that the book explains, in the order they first appear. Each concept is explained once, in the section listed here, with a link to the Python documentation. Later sections use it without explaining it again.

## Large Language Models

* **[Structured Output](../large_language_models/structured-output#pydantic)**: [Inheritance](https://docs.python.org/3/tutorial/classes.html#inheritance), [Type annotations](https://docs.python.org/3/library/typing.html)
* **[Reasoning](../large_language_models/reasoning)**: [List comprehensions](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions)
* **[Prompting](../large_language_models/prompting)**: [Function annotations](https://docs.python.org/3/tutorial/controlflow.html#function-annotations), [f-strings](https://docs.python.org/3/tutorial/inputoutput.html#formatted-string-literals), [Default argument values](https://docs.python.org/3/tutorial/controlflow.html#default-argument-values)
* **[Prompt Caching](../large_language_models/prompt-caching)**: [Reading files](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files), [Context managers](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement), [Format specifications](https://docs.python.org/3/library/string.html#formatspec)
* **[Multi-turn Interactions](../large_language_models/multi-turn-interactions)**: [Lists](https://docs.python.org/3/tutorial/datastructures.html#more-on-lists), [input()](https://docs.python.org/3/library/functions.html#input)
* **[Homework](../large_language_models/homework#how-the-program-works)**: [Data classes](https://docs.python.org/3/library/dataclasses.html)

## Tokenization

* **[Word-based Tokenization](../tokenization/word-based-tokenization)**: [Counter](https://docs.python.org/3/library/collections.html#collections.Counter), [Negative indexing](https://docs.python.org/3/library/stdtypes.html#common-sequence-operations), [match statements](https://docs.python.org/3/tutorial/controlflow.html#match-statements)
* **[Pattern-based Tokenization](../tokenization/pattern-based-tokenization)**: [Regular expressions](https://docs.python.org/3/howto/regex.html), [Raw strings](https://docs.python.org/3/howto/regex.html#the-backslash-plague), [Modules](https://docs.python.org/3/tutorial/modules.html)
* **[Morpheme-based Tokenization](../tokenization/morpheme-based-tokenization)**: [Sets](https://docs.python.org/3/tutorial/datastructures.html#sets), [SimpleNamespace](https://docs.python.org/3/library/types.html#types.SimpleNamespace), [Generator expressions](https://docs.python.org/3/tutorial/classes.html#generator-expressions)
* **[Subword Tokenization](../tokenization/subword-tokenization)**: [Bytes](https://docs.python.org/3/library/stdtypes.html#bytes-objects), [Dictionary comprehensions](https://docs.python.org/3/tutorial/datastructures.html#dictionaries), [zip()](https://docs.python.org/3/library/functions.html#zip), [repr()](https://docs.python.org/3/library/functions.html#repr)

## Language Models

* **[N-gram Models](../language_models/n-gram-models)**: [Paths](https://docs.python.org/3/library/pathlib.html), [Type aliases](https://docs.python.org/3/library/typing.html#type-aliases), [Lambda expressions](https://docs.python.org/3/tutorial/controlflow.html#lambda-expressions), [defaultdict](https://docs.python.org/3/library/collections.html#collections.defaultdict)
* **[Entropy and Perplexity](../language_models/entropy-and-perplexity)**: [Callable](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)
* **[Model Evaluation](../language_models/model-evaluation)**: [Lambdas in a loop](https://docs.python.org/3/faq/programming.html#why-do-lambdas-defined-in-a-loop-with-different-values-all-return-the-same-result), [Unpacking argument lists](https://docs.python.org/3/tutorial/controlflow.html#unpacking-argument-lists)

## Decoding Strategies

* **[Sampling](../decoding_strategies/sampling)**: [Random number generators](https://docs.python.org/3/library/random.html#random.Random)
* **[Constrained Decoding](../decoding_strategies/constrained-decoding)**: [Guards in match statements](https://docs.python.org/3/tutorial/controlflow.html#match-statements)
* **[Decoding Strategies in LLMs](../decoding_strategies/decoding-strategies-in-llms)**: [Keyword arguments](https://docs.python.org/3/tutorial/controlflow.html#keyword-arguments), [ThreadPoolExecutor](https://docs.python.org/3/library/concurrent.futures.html#threadpoolexecutor)

## Distributional Semantics

* **[Latent Semantic Analysis](../distributional_semantics/latent-semantic-analysis)**: [NumPy arrays](https://numpy.org/doc/stable/user/absolute_beginners.html)
* **[Neural Networks](../distributional_semantics/neural-networks)**: [Broadcasting](https://numpy.org/doc/stable/user/basics.broadcasting.html)
* **[Distributional Semantics in LLMs](../distributional_semantics/distributional-semantics-in-llms)**: [Starred assignment](https://docs.python.org/3/reference/simple_stmts.html#assignment-statements)
