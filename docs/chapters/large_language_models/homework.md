---
title: Homework
description: 'HW1: Large Language Models'
---

# Homework

Your task is to build a sentiment classifier with an LLM and measure how well it works. You will use the [Stanford Sentiment Treebank](https://nlp.stanford.edu/sentiment/treebank.html), and you will return to the same data in [Vector Space Models](/chapters/vector_space_models/homework).

Create a [**large_language_models.py**](https://github.com/emory-courses/nlp-essentials/blob/main/src/homework/large_language_models.py) file in the [src/homework/](https://github.com/emory-courses/nlp-essentials/tree/main/src/homework) directory. Make all requests through `generate()` in [**src/llm_client.py**](https://github.com/emory-courses/nlp-essentials/blob/main/src/llm_client.py), which you should copy into your repository. Do not change the model or the reasoning effort. Run your program from the project's root directory:

```bash
python -m src.homework.large_language_models
```

## Data

The [sentiment_treebank](https://github.com/emory-courses/nlp-essentials/tree/main/dat/sentiment_treebank) directory contains **sst_trn.tsv** (training) and **sst_dev.tsv** (development). Each line is formatted as follows, where the label ranges from `0` (very negative) to `4` (very positive):

```
[Label]\t[Document]
```

To keep the cost low, evaluate on 100 documents drawn from the development set with `sample_documents()`, which is already implemented for you.

## Task 1: Zero-shot Classification

Define `classify_zero_shot()` that takes a document and returns its label as an integer from 0 to 4.

* Do not include any examples in the prompt.
* Use structured output so that the result is always a valid label.

## Task 2: Few-shot Classification

Define `classify_few_shot()` that takes a document and a list of labeled examples, and returns its label.

* Choose the examples from the **training** set only, and use no more than 10.
* Define `select_examples()` that returns your chosen examples.

## Task 3: Evaluation

Define `evaluate()` that takes the correct labels and the predicted labels, and returns the accuracy and the confusion matrix.

## Task 4: Report

Create **reports/hw1.pdf** (at most 2 pages) containing:

1. The accuracy of the most-frequent-label baseline, your zero-shot classifier, and your few-shot classifier.
2. The confusion matrix of your better classifier.
3. An analysis of 5 documents that it classified incorrectly, with your explanation of each mistake.
4. What you changed in your prompts, and how each change affected the development accuracy.
5. The number of input and output tokens in one request of each classifier (recorded in the cache file), and the estimated cost of classifying one million documents.

## Quiz

Write your answers in the boxes below each question on your local course site, which you run as described in [Course Setup](/chapters/getting_started/course-setup). Your answers are saved as you type to **quizzes/large_language_models.json**. The boxes do not appear on the public site.

Saving the file does not submit it. Commit and push it to your repository with the rest of your homework.

1. Answer Q1 to Q6 from [LLM Foundations](llm-foundations). (0.75 pts)
2. Answer Q7 from [How LLMs Are Built](how-llms-are-built). (0.25 pts)
3. Answer Q8 and Q9 from [Comparing Models](comparing-models). (0.25 pts)
4. Answer Q10 from [Using the API](using-the-api). (0.25 pts)
5. Answer Q11 from [Prompting](prompting). (0.25 pts)
6. Answer Q12 from [Evaluation](evaluation). (0.25 pts)

## Submission

Commit and push the following to your GitHub repository:

* **src/llm_client.py**
* **src/homework/large_language_models.py**
* **dat/llm_cache.json**, the cache of responses produced by your final program
* **reports/hw1.pdf**
* **quizzes/large_language_models.json**, your quiz answers

Do **not** commit your **.env** file. Submissions containing an API key lose points, and the key must be revoked.

## Rubric

* Task 1: Zero-shot Classification (2.5 points)
* Task 2: Few-shot Classification (2.5 points)
* Task 3: Evaluation (1.5 points)
* Task 4: Report (3.5 points)
* Concept Quiz (2 points)
