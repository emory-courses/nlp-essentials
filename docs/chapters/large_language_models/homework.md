---
title: "HW1: Large Language Models"
sidebar_label: Homework
---

# Homework

Your task is to build a sentiment classifier with an LLM and measure how well it works. You will use the [Stanford Sentiment Treebank](https://nlp.stanford.edu/sentiment/treebank.html), and you will return to the same data in [Vector Space Models](/chapters/vector_space_models/homework).

Create a [**large_language_models.py**](https://github.com/emory-courses/nlp-essentials/blob/main/src/homework/large_language_models.py) file in the [src/homework/](https://github.com/emory-courses/nlp-essentials/tree/main/src/homework) directory. Make all requests with the OpenAI client as shown in [LLM API](llm-api). Use the model `gpt-6-luna` with the reasoning effort `none`, and do not change them. Run your program from the project's root directory:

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
* Use [structured output](llm-api#structured-output) so that the result is always a valid label.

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
5. The number of input and output tokens in one request of each classifier (from `response.usage`), and the estimated cost of classifying one million documents.

## Quiz

Write your answers in the boxes below each question on your local course site, which you run as described in [Course Setup](/chapters/getting_started/course-setup). Your answers are saved as you type to **quizzes/large_language_models.json**. The boxes do not appear on the public site.

Saving the file does not submit it. Commit and push it to your repository with the rest of your homework.

1. Answer Q1 to Q6 from [LLM Foundations](llm-foundations). (0.75 pts)
2. Answer Q7 and Q8 from [LLM Comparisons](llm-comparisons). (0.25 pts)
3. Answer Q9 and Q10 from [LLM API](llm-api). (0.5 pts)
4. Answer Q11 from [Reasoning](reasoning). (0.25 pts)
5. Answer Q12 from [Prompting](prompting). (0.25 pts)
6. Answer Q13 from [Prompt Caching](prompt-caching). (0.25 pts)
7. Answer Q14 from [Multi-turn Interactions](multi-turn-interactions). (0.25 pts)

## Submission

Commit and push the following to your GitHub repository:

* **src/homework/large_language_models.py**
* **reports/hw1.pdf**
* **quizzes/large_language_models.json**, your quiz answers

Do **not** commit your **.env** file. Submissions containing an API key lose points, and the key must be revoked.

## Rubric

* Task 1: Zero-shot Classification (2.5 points)
* Task 2: Few-shot Classification (2.5 points)
* Task 3: Evaluation (1.5 points)
* Task 4: Report (3.5 points)
* Concept Quiz (2 points)
