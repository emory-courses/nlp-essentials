---
title: "HW5: Distributional Semantics"
sidebar_label: Homework
due: "2027-04-07 14:30"
points:
  quiz: 3
  programming: 6
  total: 9
---

# Homework

<Due />

## Quiz

Answer all 13 questions (Q1 to Q13) that appear throughout the sections of this chapter.

## Programming

In [Homework 3](../language_models/homework#task-3-when-to-trust-an-answer), GPT-6 Luna answered 24 questions about the Oz books after reading a whole book for each. In this homework, it gets only a few passages that a search has found. In three tasks, you compare two searches, answer the questions from passages, and send a whole book only when the passages are not enough. The library has seven books: the six of this chapter and Tik-Tok of Oz.

### Getting Started

1. Get the latest course files, as described in [Course Updates](/chapters/getting_started/course-updates). In [assignments/hw5/](https://github.com/emory-courses/nlp-essentials/tree/main/assignments/hw5), you should see [main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw5/main.py) (the program) and [report.md](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw5/report.md) (the questions to answer). The books are in [dat/oz/](https://github.com/emory-courses/nlp-essentials/tree/main/dat/oz).
2. Write your code only in the places marked `TODO` in main.py. The comment of each function says what it receives and returns.
3. Give the name of a task in the terminal to run it. The program prints its results, and saves them in assignments/hw5/:

   ```bash
   python -m assignments.hw5.main task1
   ```

4. Write your answer to the question of each task in assignments/hw5/report.md, in 2-4 sentences. Use numbers or words from your own results; an answer without them does not receive full credit.

:::tip
All three tasks together cost about \$0.10, even if you try several settings. The program saves the embeddings and the answers of GPT-6 Luna, so running a task again with the same code costs nothing.
:::

### Task 1: Keywords vs. Embeddings

The program has each of the 24 questions in two wordings. The original asks "_Which company made Tiktok?_", and the reworded one "_Who manufactured the copper man with the clockwork?_".

1. Complete `split_passages()`, which splits a book into passages. Unlike `read_passages()` in [Keyword Search](distributional-semantics-in-llms#keyword-search), it lets the passages overlap: each one begins with the last paragraph of the one before it.
2. Complete `find_passages()`, which finds the passages for all questions at once by their embeddings. The keyword search with TF-IDF is already in the program.
3. Complete `hit_rate()`, which measures how often a search finds a passage with the answer.

Then run `task1`. The first table shows how many questions have the answer in the first passage, and in the first 3, 5 and 10 passages. The second table shows for each reworded question which passage is the first one with the answer. A passage counts if it is from the right book and contains the correct name or word.

**Question:** How many percentage points does each search lose from the original to the reworded questions, if the first 10 passages count? Which one loses more, and why? Explain it with the words of a question from the second table for which only one search finds the answer.

### Task 2: Answers from Passages

1. Complete `build_prompt()`, which puts the passages and the question into one text for GPT-6 Luna.
2. Set `SIZE` and `COUNT`, the size of the passages and their number for each question, and run `task2`. The program answers all 48 questions, and adds a row for this setting to the table.
3. Try at least three settings, and leave the one that you find best in the code.

The first row of the table is the result of Homework 3, where a whole book was sent for each question. As in that homework, its cost assumes that questions about the same book use the cache. You choose the setting on the same questions that measure it, so the result is probably a little too good, as in Homework 3.

**Question:** Which setting did you choose, and how do its correct answers and cost compare with a whole book for the original questions? For each question, the program of Homework 3 was given something that a real user would not give it. What is it, and how would the comparison change without it?

### Task 3: When the Passages Are Not Enough

If the passages do not have the answer, GPT-6 Luna should write "unknown". The program can then send a whole book, which your code chooses.

1. Complete `choose_book()`, which chooses the book that most of the passages come from.
2. Complete `answer_question()`, which asks with the passages first, and with the chosen book only if the answer is "unknown".

Then run `task3`, which uses your setting from Task 2. The first table compares both plans, with the passages only and with a book after "unknown". The second table lists the questions for which a book was sent, and those whose final answer is wrong.

**Question:** For each wording, how many more correct answers does your program give when it can send a book, and how much does this add to the cost? Choose a wrong final answer from the second table, and explain why sending a book did not prevent it.

## Submission

Everything for this homework is in the folder assignments/hw5/. Commit and push the whole folder to your GitHub repository. Your results must come from the code that you submit.

| File | Who writes it |
|---|---|
| quiz.json | **You**: the quiz answers that you type on your local course site |
| main.py | **You**: your code |
| report.md | **You**: your answers to the questions |
| answers.json | The program: the answers of GPT-6 Luna |
| results.json | The program: the results of the tasks |
| results.md | The program: the tables |

The program also saves the embeddings in the folder embeddings. It is large, so Git ignores it, and you do not submit it. Do not commit your .env file. Submissions containing an API key lose points, and the key must be revoked.

:::tip
Do not change the files that the program writes. If you change your code, run the task again.
:::

## Rubric

* Concept Quiz (3 points)
* Task 1: Keywords vs. Embeddings (2 points)
  * `split_passages()`, `find_passages()` and `hit_rate()` are correct. (1)
  * Answer (1)
* Task 2: Answers from Passages (2 points)
  * `build_prompt()` is correct, and at least three settings are compared. (1)
  * Answer (1)
* Task 3: When the Passages Are Not Enough (2 points)
  * `choose_book()` and `answer_question()` are correct. (1)
  * Answer (1)

## References

1. Program: [assignments/hw5/main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw5/main.py).
2. The Oz books by L. Frank Baum, from Project Gutenberg (see [Homework 2](../tokenization/homework#references)).
3. [Pricing](https://developers.openai.com/api/docs/pricing), OpenAI documentation.
