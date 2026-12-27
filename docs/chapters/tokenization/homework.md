---
title: "HW2: Tokenization"
status: done
sidebar_label: Homework
points:
  quiz: 2
  programming: 7
  total: 9
---

# Homework

This homework is due on Monday, February 22, 2027, at 2:30 PM.

This homework has two parts: a concept quiz on the sections of this chapter, and a programming assignment in which you train a tokenizer, compare it with that of GPT, and use the GPT tokenizer to estimate what a large task would cost.

## Quiz

Answer all 10 questions (Q1 to Q10) that appear throughout the sections of this chapter. Use the example discussed in class for each question: a correct answer without it receives only partial or no credit.

## Programming

The text for this assignment is seven books of the Oz series by L. Frank Baum: the first six, which begin with [The Wonderful Wizard of Oz](https://en.wikipedia.org/wiki/The_Wonderful_Wizard_of_Oz), and the eighth, [Tik-Tok of Oz](https://en.wikipedia.org/wiki/Tik-Tok_of_Oz). They have about 303,000 words. In three short tasks, you train a BPE tokenizer on the first six books, test it on Tik-Tok of Oz, and plan how to ask an LLM questions about all seven books without paying too much. A fourth task gives extra credit.

You may use AI tools to help with the code, but write the answers to the questions yourself, from your own results.

### Getting Started

1. Get the latest course files, as described in [Course Updates](/chapters/getting_started/course-updates). In [assignments/hw2/](https://github.com/emory-courses/nlp-essentials/tree/main/assignments/hw2), you should see [main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw2/main.py) (the program) and [report.md](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw2/report.md) (the questions to answer). The books are in [dat/oz/](https://github.com/emory-courses/nlp-essentials/tree/main/dat/oz).
2. Write your code only in the places marked `TODO` in main.py. The comment of each function says what it receives and returns.
3. Give the name of a task in the terminal to run it. The program prints its results, and saves them in assignments/hw2/:

   ```bash
   python -m assignments.hw2.main task1
   ```

4. Write your answer to the question of each task in assignments/hw2/report.md, in 2-3 sentences. Use numbers or words from your own results; an answer without them does not receive full credit.

:::tip
This homework costs nothing. The program never calls the API: it counts the tokens on your computer with `o200k_base`, the GPT tokenizer that you installed in [Homework 0](/chapters/getting_started/homework).
:::

### Task 1: BPE Training

The program trains 2,000 merges on the first six books with `train()` from [Subword Tokenization](subword-tokenization#byte-pair-encoding). It then counts the tokens of two texts that are not part of the training text: Tik-Tok of Oz and [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt).

Applying 2,000 merges to every chunk of a book, as `tokenize_bpe()` does, is slow. A book has tens of thousands of chunks, however, but only a few thousand different ones, and the same chunk is always split in the same way. Complete `count_tokens()`, which splits each distinct chunk only once and counts its tokens as many times as the chunk appears. Then run `task1`. The training takes less than a minute on most computers.

**Question:** Into how many tokens does your tokenizer split Tik-Tok of Oz with 500, 1,000 and 2,000 merges? Going from 500 to 1,000 merges reduces this number more than going from 1,000 to 2,000, although the second step adds twice as many merges. Why?

### Task 2: Your Tokenizer vs. GPT

Complete `compare_words()`, which counts the tokens of each word with your tokenizer and with `gpt_tokens()`. Then run `task2`. A tokenizer keeps a word whole if the word is a single token. For Tik-Tok of Oz and for emory-wiki.txt, the program looks at the words that follow a space. It prints how many of them each tokenizer keeps whole, and lists the most frequent words that only one of the two keeps whole. The number after a word is how many tokens the other tokenizer splits it into.

**Question:** GPT keeps more words whole than your tokenizer in both texts, but the difference is much larger in emory-wiki.txt than in Tik-Tok of Oz. Why? Use two words from your results in your explanation: one that only your tokenizer keeps whole, and one that only GPT keeps whole.

### Task 3: Prompt Design

Suppose that you want GPT-6 Luna to answer the 12 questions in `QUESTIONS`, one per request, from the text of the books. The program compares two plans: every request has all seven books, or only the book with the answer. Design the prompt, and complete the functions that estimate its input cost:

1. Write `INSTRUCTIONS`, which tell the model how to answer: what to use as its source, how long the answer should be, and what to do if the books do not have the answer.
2. Complete `build_messages()`, which puts the instructions, the books and the question into messages. Arrange them so that as much as possible can be read from the cache. As described in [Prompt Caching](../large_language_models/prompt-caching#prefix), a cached prefix must end where a message ends. Put the books in the `developer` message: in our tests, GPT-6 Luna did not read them from the cache when they were in a `user` message of their own.
3. Complete `cached_tokens()`, which counts the tokens that a request shares with an earlier one.
4. Complete `request_cost()` with the equation in [Cost](../large_language_models/prompt-caching#cost). If a request has more than 272,000 input tokens, all of its input prices are twice as high (see [Price and Context Window](../large_language_models/llm-comparisons#price-and-context-window)).

Then run `task3`. The estimate assumes that you send all requests within 30 minutes, and leaves out the few tokens that the API adds around each message.

**Question:** How much does caching save for each of the two plans? Without caching, sending all seven books takes about 7 times as many input tokens as one book per request, but costs far more than 7 times as much. Why?

### Task 4: Less Text (Extra Credit)

This task is optional, and needs no code. Use the table of Task 3.

**Question:** Sending only one book is much cheaper. Give a question about the books that this plan could not answer, although sending all seven could. How would you answer such questions for less than the price of sending all seven books each time?

## Submission

Everything for this homework is in the folder assignments/hw2/. Commit and push the whole folder to your GitHub repository. Your results must come from the code that you submit.

| File | Who writes it |
|---|---|
| quiz.json | **You**: the quiz answers that you type on your local course site |
| main.py | **You**: your code |
| report.md | **You**: your answers to the questions |
| merges.json | The program: the merges of your tokenizer |
| results.json | The program: the results of the tasks |
| results.md | The program: the tables |

:::tip
Do not change the files that the program writes. If you change your code, run the task again.
:::

## Rubric

* Concept Quiz (2 points)
* Task 1: BPE Training (2 points)
  * `count_tokens()` is correct. (1)
  * Answer (1)
* Task 2: Your Tokenizer vs. GPT (2 points)
  * `compare_words()` is correct. (1)
  * Answer (1)
* Task 3: Prompt Design (3 points)
  * The instructions say what to use as the source, how long the answer should be, and what to do if the books do not have the answer. (0.5)
  * The messages have the whole prompt, and make use of the cache. (0.5)
  * `cached_tokens()` and `request_cost()` are correct. (1)
  * Answer (1)
* Task 4: Less Text (1 point of extra credit)
  * Answer (1)

## References

1. Program: [assignments/hw2/main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw2/main.py).
2. The Oz books by L. Frank Baum, from Project Gutenberg: [The Wonderful Wizard of Oz](https://www.gutenberg.org/ebooks/55), [The Marvelous Land of Oz](https://www.gutenberg.org/ebooks/54), [Ozma of Oz](https://www.gutenberg.org/ebooks/486), [Dorothy and the Wizard in Oz](https://www.gutenberg.org/ebooks/420), [The Road to Oz](https://www.gutenberg.org/ebooks/485), [The Emerald City of Oz](https://www.gutenberg.org/ebooks/517) and [Tik-Tok of Oz](https://www.gutenberg.org/ebooks/956). Line breaks, quotes and dashes were made consistent.
3. [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching), OpenAI documentation.
4. [Pricing](https://developers.openai.com/api/docs/pricing), OpenAI documentation.
5. [tiktoken](https://github.com/openai/tiktoken), OpenAI.
