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

Most pages of this chapter use a trigram model. In three tasks, you run the same functions with GPT-6 Luna as the language model: you compare greedy search with beam search, choose between temperature, top-k and top-p, and write titles under a constraint.

### Getting Started

1. Get the latest course files, as described in [Course Updates](/chapters/getting_started/course-updates). In [assignments/hw4/](https://github.com/emory-courses/nlp-essentials/tree/main/assignments/hw4), you should see [main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw4/main.py) (the program) and [report.md](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw4/report.md) (the questions to answer).
2. Write your code only in the places marked `TODO` in main.py. The comment of each function says what it receives and returns.
3. Give the name of a task to run it. The program prints its results, and saves them in assignments/hw4/:

   ```bash
   python -m assignments.hw4.main task1
   ```

4. Answer the question of each task in assignments/hw4/report.md, in 2-4 sentences. Use numbers or words from your own results; an answer without them does not receive full credit.

:::tip
Running all tasks costs about \$0.02, and Tasks 1 and 2 take one to two minutes each. The program saves the probabilities of GPT-6 Luna in answers.json, so you can change your code and run a task again for free.
:::

### How the Program Works

The class `GPTModel` makes GPT-6 Luna look like a trigram model: `model[pair]` gives the probabilities of the next pairs. There are two differences:

* The first item of a pair is the whole text so far, and the second is the next token. For example, `('Ozma looked at the', ' stars')` can be followed by `('Ozma looked at the stars', ' and')`.
* The probabilities come from the API, with one request for every token. It returns at most the 20 most probable tokens, so no other token can ever be chosen.

A text ends at its first period, question mark or exclamation mark. A few texts can have a missing space or a strange word, because GPT-6 Luna is not made to continue a sentence in the middle.

### Task 1: Greedy vs. Beam Search

1. Complete `next_probs()`, which turns the log probabilities of the API into probabilities. All tasks need it.
2. Complete `score()`, which calculates the score of a text as in [Beam Search](beam-search#beam).

Then run `task1`. It continues 8 beginnings, such as "_Ozma looked at the_", with the trigram model and with GPT-6 Luna. The trigram model sees only the last two words of a beginning.

In the table, *Greedy* and *Beam* are the scores of the texts from greedy search and from beam search with a beam size of 3. *Difference* is how much higher the second score is. The texts are printed below the table, and stop after 20 pairs if they have not ended before.

**Question:** How much does beam search improve the score compared with greedy search, for the trigram model and for GPT-6 Luna? What explains the difference between the two models?

### Task 2: Temperature, Top-k and Top-p

GPT-6 Luna writes 40 titles for a new Oz book with each of seven settings. A setting such as "k = 3" changes only top-k, while the temperature and top-p stay at 1.

1. Complete `share_usable()`. A title is usable if it has at most 6 words, and equal titles count only once.
2. Run `task2`, choose one of the settings for `SETTING`, and run it again. The table then marks your choice with "(chosen)".

The table has three numbers for each setting. The first five titles of each are printed below it.

* *Different titles* is the number of different titles, divided by 40.
* *Usable titles* is the result of your `share_usable()`.
* *Average probability* is how probable the tokens of a title are for GPT-6 Luna on average, before the setting changes any probability. The program calculates it with your `score()`.

With 40 titles, a difference of a few percentage points can be chance.

**Question:** Which setting did you choose for the titles, and which numbers support it? Compare it with a setting of another method (temperature, top-k or top-p). What does the average probability say about the difference between the two?

### Task 3: Titles with Exactly Six Words

Now every title must have exactly 6 words, and a constraint makes sure of it, as in [Constrained Decoding](constrained-decoding#allowed-words).

1. Complete `allowed_pairs()`, which returns the pairs that may come next. A title may end only after its sixth word, and a seventh word may never begin. A word can consist of several tokens, so count words, not tokens.
2. Complete `write_title()`, which writes a title with `constrain()` and your `allowed_pairs()`. It also returns how probable the allowed tokens were at each step.

Then run `task3`. The first table compares 40 titles without the constraint (the setting "T = 1" of Task 2) and 40 with it. *Exactly 6 words* counts the complete titles with 6 words. A word is everything between two spaces, so "_EmeraldCity_" counts as one.

The second table has a row for each different title with the constraint. It shows the step of the title where the allowed tokens had the lowest probability:

* *Allowed before* is the probability that all allowed tokens had together, before the constraint.
* *Preferred token* is the most probable token of GPT-6 Luna, with its probability. It can be a token that is not allowed.
* *Written token* is the token that your function wrote.

**Question:** How many titles have exactly 6 words without and with the constraint? Choose a title with the constraint that does not read well, and use its row in the table to explain where it went wrong. What could you change so that fewer titles go wrong?

## Submission

Everything for this homework is in the folder assignments/hw4/. Commit and push the whole folder to your GitHub repository. Your results must come from the code that you submit.

| File | Who writes it |
|---|---|
| quiz.json | **You**: the quiz answers that you type on your local course site |
| main.py | **You**: your code |
| report.md | **You**: your answers to the questions |
| answers.json | The program: the probabilities of GPT-6 Luna |
| results.json | The program: the results of the tasks |
| results.md | The program: the tables |

Do not commit your .env file. Submissions containing an API key lose points, and the key must be revoked.

:::tip
Do not change the files that the program writes. If you change your code, run the task again.
:::

## Rubric

* Concept Quiz (2.5 points)
* Task 1: Greedy vs. Beam Search (2 points)
  * `next_probs()` is correct. (0.5)
  * `score()` is correct. (0.5)
  * Answer (1)
* Task 2: Temperature, Top-k and Top-p (1.5 points)
  * `share_usable()` is correct, and the setting is chosen from the results. (0.5)
  * Answer (1)
* Task 3: Titles with Exactly Six Words (3 points)
  * `allowed_pairs()` is correct. (0.5)
  * `write_title()` is correct. (1)
  * Answer (1.5)

## References

1. Program: [assignments/hw4/main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw4/main.py).
2. [Pricing](https://developers.openai.com/api/docs/pricing), OpenAI documentation.
