---
title: "HW4: Decoding Strategies"
status: done
sidebar_label: Homework
due: "2027-03-29 14:30"
points:
  quiz: 2.5
  programming: 6.5
  total: 9
---

# Homework

<Due />

## Quiz

Answer all 12 questions (Q1 to Q12) that appear throughout the sections of this chapter.

## Programming

Most pages of this chapter apply decoding strategies to a trigram model. In three tasks, you apply them to the probabilities of a real LLM, check whether they explain what it writes, and use what you find to decide on its settings.

### Getting Started

1. Get the latest course files, as described in [Course Updates](/chapters/getting_started/course-updates). In [assignments/hw4/](https://github.com/emory-courses/nlp-essentials/tree/main/assignments/hw4), you should see [main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw4/main.py) (the program) and [report.md](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw4/report.md) (the questions to answer).
2. Write your code only in the places marked `TODO` in main.py. The comment of each function says what it receives and returns.
3. Give the name of a task in the terminal to run it. The program prints its results, and saves them in assignments/hw4/:

   ```bash
   python -m assignments.hw4.main task1
   ```

4. Write your answer to the question of each task in assignments/hw4/report.md, in 2-4 sentences. Use numbers or words from your own results; an answer without them does not receive full credit.

:::tip
Running all tasks once costs about \$0.02. The program saves the answers of GPT-6 Luna in answers.json, so it calls the API only the first time. If you change your code, you can run a task again for free.
:::

### Task 1: Predict What GPT Writes

The API returns the log probabilities of up to 20 of the most probable tokens. From these numbers, you can estimate what a temperature or top-p will do, before you send a request with these settings.

1. Complete `reshape()`, which applies a temperature and then top-p. It works like [`apply_temperature()`](sampling#temperature) and [`top_p()`](sampling#top-k-and-top-p), but it starts from log probabilities. You may import both functions from `src/sampling.py`, or write your own version. In that case, work out first what raising a probability to the power of $1/T$ means for its logarithm.
2. Complete `distance()`, which measures how far your expected probabilities are from the tokens that were written. It is 0 if they are the same, and 1 if they have nothing in common.

Then run `task1`. The program uses three requests, and looks only at the first token of each answer:

* **author:** Who wrote The Wonderful Wizard of Oz?
* **story:** Continue "_The Tin Woodman raised his_".
* **character:** Suggest a first name for a new character in an Oz book.

It sends each request 5 times without any settings, to get the average log probabilities of the first token. Then it sends each request 50 times with each of three settings: a temperature of 0.5, a temperature of 1.5, and a top-p of 0.5. The setting that is not changed stays at 1.

The table has one row for each request and setting:

* *Tokens kept* is the number of tokens in the result of your `reshape()`. The API can return fewer than 20 tokens, so this number can be small even if top-p is 1.
* *Best token* is the most probable first token, which can be only the beginning of a name, such as "_L_" for "_L. Frank Baum_".
* *Original* is the probability of the best token at a temperature of 1, divided by the sum for all tokens that the API returned.
* *Expected* is its probability after your `reshape()`, and *Written* is how often GPT-6 Luna really wrote it.
* *Distance* is the result of your `distance()`, which compares all tokens, not only the best one.

**Question:** In which request, and with which setting, does the probability of the best token change most between *Original* and *Expected*? In which request does it not change at all, and why? Where is the distance between your expected probabilities and the tokens that GPT-6 Luna wrote the largest, and what could be a reason?

### Task 2: Choose a Temperature

GPT-6 Luna solves 8 calculations, and invents titles of exactly 6 words for a new Oz book, at five temperatures. For the calculations, it writes only the number, without any steps.

1. Complete `share_correct()`, which returns the share of correct answers to a calculation.
2. Complete `share_usable()`. A title is usable if it has exactly 6 words, and equal titles count only once.
3. Run `task2`, choose a temperature for each of the two tasks in `SETTINGS`, and run it again. The table then marks your choices with "(chosen)".

At each temperature, the program asks for 40 titles, and prints the first five of them below the table, so that you can see how they change. Each calculation is asked 10 times at each temperature, but at 0, the 10 answers are almost always the same, so they tell you no more than one. A small difference between two temperatures can therefore be chance. Look at the whole column before you choose.

**Question:** Which temperature did you choose for the calculations, and which for the titles? Support both with your results. Why does a high temperature affect the two tasks differently?

### Task 3: When a Vote Helps

Complete `vote_accuracy()`, which splits the answers to a calculation into groups of `n`, lets each group [vote](decoding-strategies-in-llms#majority-vote), and returns the share of correct votes. Then run `task3`. The program asks 6 calculations, some of them much harder than those of Task 2, 45 times each in two ways, at a temperature of 1: GPT-6 Luna writes only the number, or its steps first.

The table has two rows for each calculation, and *Answers* says which of the two ways it is: *number only* or *with steps*. *Correct* is the right result, and *Most common* is the answer that GPT-6 Luna gave most often, with its share of the 45 answers. If two answers are equally common, `vote()` takes the one that came first, so a wrong answer can be shown although the right one is just as common. The last three columns are the shares of correct votes over 1, 5 and 15 answers. A vote over 1 answer is the same as a single answer. The 45 answers make only three votes over 15, so a difference of one vote in this column can be chance.

**Question:** Choose a row in which a vote over 15 answers is no better than a single answer. What would a vote over 100 answers probably return there, and what in your table tells you?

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
