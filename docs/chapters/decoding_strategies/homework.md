---
title: "HW4: Decoding Strategies"
status: done
sidebar_label: Homework
points:
  quiz: 2.5
  programming: 6.5
  total: 9
---

# Homework

This homework is due on Monday, March 29, 2027, at 2:30 PM.

This homework has two parts: a concept quiz on the sections of this chapter, and a programming assignment in which you predict how the settings of GPT-6 Luna change what it writes, choose a temperature for two different tasks, and find out when a majority vote helps.

## Quiz

Answer all 12 questions (Q1 to Q12) that appear throughout the sections of this chapter. Use the example discussed in class for each question: a correct answer without it receives only partial or no credit.

## Programming

Most pages of this chapter apply decoding strategies to a trigram model. In three tasks, you apply them to the probabilities of a real LLM, check whether they explain what it writes, and use what you find to decide on its settings.

You may use AI tools to help with the code, but write the answers to the questions yourself, from your own results.

### Getting Started

1. Get the latest course files, as described in [Course Updates](/chapters/getting_started/course-updates). In [assignments/hw4/](https://github.com/emory-courses/nlp-essentials/tree/main/assignments/hw4), you should see [main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw4/main.py) (the program) and [report.md](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw4/report.md) (the questions to answer).
2. On the OpenAI platform, create a project for this homework with an API key and a monthly spend limit of \$2, as in [Homework 1](../large_language_models/homework#getting-started), and put the key in your .env file.
3. Write your code only in the places marked `TODO` in main.py. The comment of each function says what it receives and returns.
4. Give the name of a task in the terminal to run it. The program prints its results, and saves them in assignments/hw4/:

   ```bash
   python -m assignments.hw4.main task1
   ```

5. Write your answer to the question of each task in assignments/hw4/report.md, in 2-4 sentences. Use numbers or words from your own results; an answer without them does not receive full credit.

:::tip
Running all tasks once costs about \$0.02. The program saves the answers of GPT-6 Luna in answers.json, so it calls the API only the first time. If you change your code, you can run a task again for free.
:::

### Task 1: Predict What GPT Writes

The API returns the log probabilities of up to 20 of the most probable tokens. From these numbers, you can calculate what any temperature and top-p will do, before you send a request with these settings.

1. Complete `reshape()`, which applies a temperature and then top-p. It works like `apply_temperature()` and `top_p()` in [Sampling](sampling#temperature), but it starts from log probabilities. Work out first what raising a probability to the power of $1/T$ means for its logarithm.
2. Complete `distance()`, which measures how far your expected probabilities are from the tokens that were written. It is 0 if they are the same, and 1 if they have nothing in common.

Then run `task1`. The program sends three requests, each 50 times with three settings, and looks only at the first token of each answer. In the table, *Best token* is the most probable first token, which can be only the beginning of a name, such as "_L_" for "_L. Frank Baum_". *Original* is its probability at a temperature of 1, *Expected* is the one after your `reshape()`, and *Written* is how often GPT-6 Luna really wrote it.

**Question:** In which request does the probability of the best token change most between *Original* and *Expected*, in which does it not change at all, and why? Where is the distance between your expected probabilities and the tokens that GPT-6 Luna wrote the largest, and what could be a reason?

### Task 2: Choose a Temperature

GPT-6 Luna solves 8 calculations, and invents titles of exactly 6 words for a new Oz book, at five temperatures.

1. Complete `share_correct()`, which returns the share of correct answers to a calculation.
2. Complete `share_usable()`. A title is usable if it has exactly 6 words, and equal titles count only once.
3. Run `task2`, choose a temperature for each of the two tasks in `SETTINGS`, and run it again.

Each calculation is asked 10 times at each temperature, but at 0, the 10 answers are almost always the same, so they tell you no more than one. A small difference between two temperatures can therefore be chance. Look at the whole column before you choose.

**Question:** Which temperature did you choose for the calculations, and which for the titles? Support both with your results. Why does a high temperature affect the two tasks differently?

### Task 3: When a Vote Helps

Complete `vote_accuracy()`, which splits the answers to a calculation into groups of `n`, lets each group [vote](decoding-strategies-in-llms#majority-vote), and returns the share of correct votes. Then run `task3`. The program asks 6 calculations, some of them much harder than those of Task 2, 45 times each in two ways: GPT-6 Luna writes only the number, or its steps first.

In the table, *Correct* is the right result, and *Most common* is the answer that GPT-6 Luna gave most often, with its share of the 45 answers. The last three columns are the shares of correct votes over 1, 5 and 15 answers. A vote over 1 answer is the same as a single answer. The 45 answers make only three votes over 15, so a difference of one vote in this column can be chance.

**Question:** For which calculations does a vote over 15 answers do better than a single answer, and for which does it not? Would a vote over 100 answers help with those, and why or why not?

## Submission

Everything for this homework is in the folder assignments/hw4/. Commit and push the whole folder to your GitHub repository. Your results must come from the code that you submit.

| File | Who writes it |
|---|---|
| quiz.json | **You**: the quiz answers that you type on your local course site |
| main.py | **You**: your code |
| report.md | **You**: your answers to the questions |
| answers.json | The program: the answers of GPT-6 Luna |
| results.json | The program: the results of the tasks |
| results.md | The program: the tables |

Do not commit your .env file. Submissions containing an API key lose points, and the key must be revoked.

:::tip
Do not change the files that the program writes. If you change your code, run the task again.
:::

## Rubric

* Concept Quiz (2.5 points)
* Task 1: Predict What GPT Writes (2.5 points)
  * `reshape()` is correct. (1)
  * `distance()` is correct. (0.5)
  * Answer (1)
* Task 2: Choose a Temperature (1.5 points)
  * `share_correct()` and `share_usable()` are correct, and the temperatures are chosen from the results. (0.5)
  * Answer (1)
* Task 3: When a Vote Helps (2.5 points)
  * `vote_accuracy()` is correct. (1)
  * Answer (1.5)

## References

1. Program: [assignments/hw4/main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw4/main.py).
2. [Pricing](https://developers.openai.com/api/docs/pricing), OpenAI documentation.
