---
title: "HW3: Language Models"
status: done
sidebar_label: Homework
points:
  quiz: 3
  programming: 6
  total: 9
---

# Homework

This homework is due on Wednesday, March 3, 2027, at 2:30 PM.

This homework has two parts: a concept quiz on the sections of this chapter, and a programming assignment in which you build a trigram model, compare its predictions with those of GPT, and use the probabilities of GPT to decide which of its answers to trust.

## Quiz

Answer all 14 questions (Q1 to Q14) that appear throughout the sections of this chapter. Use the example discussed in class for each question: a correct answer without it receives only partial or no credit.

## Programming

The training text is the first six Oz books, as in this chapter. In three tasks, you measure what more text and more context do for a model that counts, see what a much longer context does for GPT-6 Luna, and answer questions about the books by sending a book only when the model is unsure.

You may use AI tools to help with the code, but write the answers to the questions yourself, from your own results.

### Getting Started

1. Get the latest course files, as described in [Course Updates](/chapters/getting_started/course-updates). In [assignments/hw3/](https://github.com/emory-courses/nlp-essentials/tree/main/assignments/hw3), you should see [main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw3/main.py) (the program) and [report.md](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw3/report.md) (the questions to answer). The books are in [dat/oz/](https://github.com/emory-courses/nlp-essentials/tree/main/dat/oz).
2. On the OpenAI platform, create a project for this homework with an API key and a monthly spend limit of \$2, as in [Homework 1](../large_language_models/homework#getting-started), and put the key in your .env file.
3. Write your code only in the places marked `TODO` in main.py. The comment of each function says what it receives and returns.
4. Give the name of a task in the terminal to run it. The program prints its results, and saves them in assignments/hw3/:

   ```bash
   python -m assignments.hw3.main task1
   ```

5. Write your answer to the question of each task in assignments/hw3/report.md, in 2-3 sentences. Use numbers or words from your own results; an answer without them does not receive full credit.

:::tip
Running all three tasks once costs about \$0.06, almost all of it in Task 3. Task 1 is free, and Task 2 costs less than \$0.01.
:::

### Task 1: More Text, More Context

Build a model that uses up to two words of context. It mixes three models, as in [Interpolation](smoothing#interpolation): the probability after two words is mixed with the probability after one word, which is mixed with the smoothed unigram probability.

1. Complete `count_next()`, which counts the words that follow each context of one or two words.
2. Complete `probability()`, which mixes the models with the weights given in `WEIGHTS`, chosen on the sixth book. It can call itself with a shorter context.
3. Complete `perplexity()`, which works like the one in [Entropy and Perplexity](entropy-and-perplexity#perplexity), but for contexts of 0, 1 or 2 words.

Then run `task1`. The program trains your model on one book, then on two, and so on up to six. Each time, it measures the perplexity on two texts, Tik-Tok of Oz and [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt), with no context, one word and two words. It also prints how many words of each text are unknown, which means that they are not in the training books.

**Question:** With two words of context, how does the perplexity on Tik-Tok of Oz change from one training book to six, and how does it change on emory-wiki.txt? Why does more training text help with only one of the two?

### Task 2: Your Model vs. GPT

Complete `predict()`, which returns the most probable next word after two words. Then run `task2`. The program predicts the next word at 100 places in Tik-Tok of Oz, and at 100 places in [clockmaker.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/clockmaker.txt), a short story written for this homework. It compares three predictions: your model with the last two words, GPT-6 Luna with the same two words, and GPT-6 Luna with the last 50 words. It also lists up to 12 places in each text where only your model or only GPT with 50 words was right, with the correct word in brackets.

**Question:** How much does GPT-6 Luna gain in each of the two texts from 50 words of context instead of two? Suppose that you change your model to count what follows the last 50 words. Would it gain as much, and why or why not?

### Task 3: When to Trust an Answer

GPT-6 Luna can answer many questions about the Oz books without seeing them, but not all. Sending the book gives better answers, but a book has 48,000 to 68,000 tokens. The program asks 24 questions, each without the book and with it, and compares three plans: no book at all, a book for every question, and a book only for questions whose first answer has a confidence below `THRESHOLD`.

1. Complete `confidence()`, which calculates the confidence of an answer from the log probabilities of its tokens.
2. Run `task3`. The program saves the answers in answers.json, so it calls the API only the first time.
3. Look at the table of answers, choose a value for `THRESHOLD`, and run `task3` again. Try several values, which costs nothing, and keep the one that you find best.

You choose the threshold on the same 24 questions that measure it, so the result is probably a little too good. A fair test needs other questions, as in [Model Evaluation](model-evaluation#data-split).

The plans are compared by the number of correct answers and by their cost. The cost assumes that questions about the same book are sent one after another, so that the first one saves the book in the [cache](../large_language_models/prompt-caching#cost) and the others read it from there.

**Question:** Which threshold did you choose, and how do its correct answers and cost compare with sending a book for every question? Give a wrong answer that your threshold does not catch, and explain why no reasonable threshold would catch it.

## Submission

Everything for this homework is in the folder assignments/hw3/. Commit and push the whole folder to your GitHub repository. Your results must come from the code that you submit.

| File | Who writes it |
|---|---|
| quiz.json | **You**: the quiz answers that you type on your local course site |
| main.py | **You**: your code |
| report.md | **You**: your answers to the questions |
| answers.json | The program: the answers of GPT-6 Luna in Task 3 |
| results.json | The program: the results of the tasks |
| results.md | The program: the tables |

Do not commit your .env file. Submissions containing an API key lose points, and the key must be revoked.

:::tip
Do not change the files that the program writes. If you change your code, run the task again.
:::

## Rubric

* Concept Quiz (3 points)
* Task 1: More Text, More Context (2.5 points)
  * `count_next()`, `probability()` and `perplexity()` are correct. (1.5)
  * Answer (1)
* Task 2: Your Model vs. GPT (1.5 points)
  * `predict()` is correct. (0.5)
  * Answer (1)
* Task 3: When to Trust an Answer (2 points)
  * `confidence()` is correct, and the threshold is chosen from the results. (1)
  * Answer (1)

## References

1. Program: [assignments/hw3/main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw3/main.py).
2. The Oz books by L. Frank Baum, from Project Gutenberg (see [Homework 2](../tokenization/homework#references)).
3. [Pricing](https://developers.openai.com/api/docs/pricing), OpenAI documentation.
