---
title: "HW5: Distributional Semantics"
status: done
sidebar_label: Homework
due: "2027-04-07 14:30"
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

In [Word2Vec](word2vec#limitations), fastText made vectors for new words from pieces of 3 and 4 characters. LLMs work with other pieces: the tokens of a tokenizer. In three tasks, you make word vectors from the tokens of the GPT tokenizer and of your own BPE tokenizer, choose how many merges it needs, and compare your vectors with those of an embedding model.

### Getting Started

1. Get the latest course files, as described in [Course Updates](/chapters/getting_started/course-updates). In [assignments/hw5/](https://github.com/emory-courses/nlp-essentials/tree/main/assignments/hw5), you should see [main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw5/main.py) (the program) and [report.md](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw5/report.md) (the questions to answer). The books are in [dat/oz/](https://github.com/emory-courses/nlp-essentials/tree/main/dat/oz).
2. Write your code only in the places marked `TODO` in main.py. The comment of each function says what it receives and returns.
3. Give the name of a task in the terminal to run it. The program prints its results, and saves them in assignments/hw5/:

   ```bash
   python -m assignments.hw5.main task1
   ```

4. Write your answer to the question of each task in assignments/hw5/report.md, in 2-4 sentences. Use numbers or words from your own results; an answer without them does not receive full credit.

:::tip
All three tasks together cost less than \$0.01. Each takes about a minute or two when you run it for the first time. The program saves the trained models and the embeddings, so running a task again is faster and free.
:::

### How the Program Works

The program trains the network of [Skip-gram](word2vec#skip-gram) on the first six Oz books, with the same settings as in the chapter. Only the input changes: each word is given as its pieces, as for [fastText](word2vec#limitations). All words are in lowercase. The *known words* are those that appear at least five times in the six books. The *new words* are 1,922 words of the eighth book, Tik-Tok of Oz, that are not among the known words. Words with fewer than four letters are used in training, but they are not counted as new words and cannot be neighbors.

### Task 1: Pieces of New Words

1. Complete `gpt_pieces()`, which splits a word into the tokens of the [GPT tokenizer](../tokenization/tokenization-in-llms#gpt-tokenizer).
2. Complete `bpe_pieces()`, which splits a word with the merges of a [BPE tokenizer](../tokenization/subword-tokenization#byte-pair-encoding). The program trains the merges on the six books.
3. Complete `word_vectors()`, which makes the vectors of words from the embeddings of their pieces.

Then run `task1`. The first table compares Word2Vec, fastText, and the models with your two tokenizers. Your BPE tokenizer has 1,000 merges in this task; you choose the number in Task 2. A new word gets a vector if the model knows at least one of its pieces. The second table shows the nearest neighbor of ten new words among the known words, with the pieces that each tokenizer splits them into.

**Question:** What share of the new words gets a vector with the GPT tokenizer, and what share with our BPE? Use the first table and a new word from the second one to explain the difference. Why is this not a problem for GPT-6 Luna, which works with such tokens itself?

### Task 2: Number of Merges

Is a neighbor good? To judge this for all new words, the program uses the similarity of two words according to text-embedding-3-small, the [embedding model](distributional-semantics-in-llms#text-embeddings) of the chapter.

1. Complete `neighbor_score()`. It finds the nearest neighbor of each new word with your vectors, and returns how similar the two words are on average for the embedding model.
2. Set `MERGES`, the number of merges of your tokenizer, and run `task2`. The table gets a row for each number that you try.
3. Try at least three numbers that differ clearly from each other, and leave the one that you find best in the code.

The table has two scores for each model:

* *Any neighbor* is the score if every known word can be the neighbor.
* *Neighbor with a different beginning* is the score if the first three letters of the two words must differ, so "_chapter_" cannot be the neighbor of "_chapters_".

The first row shows the score of a neighbor that is chosen at random. A new word without a vector counts as 0, so a model with many such words can have a lower score than this. Differences of less than 0.01 can be chance.

**Question:** Which number of merges did you choose, and which numbers support it? How do the scores change if a neighbor must have a different beginning, and what does this tell you about what the model has learned from the pieces?

### Task 3: Your Vectors vs. an Embedding Model

The program takes the 2,156 paragraphs of the six books that have at least 40 words, and guesses which book each one comes from. As in [Classification](distributional-semantics-in-llms#classification), softmax regression learns this from labeled paragraphs.

1. Complete `text_vectors()`, which makes the vector of a text as the average of the vectors of its words.
2. Complete `classify()`, which trains softmax regression and predicts the books of new paragraphs.

Then run `task3`. The first table shows how many of 656 new paragraphs are guessed correctly with 60, 300 and 1,500 labeled paragraphs. Each number is the average of three random choices of paragraphs. The bag of words and the embedding model are given, and the model with your tokenizer uses your `MERGES`. The second table lists the words with the largest weights for each book when the input is a bag of words.

**Question:** How do bag of words and the embedding model compare with 60 and with 1,500 labeled paragraphs? Explain the result with words from the second table. Name a task for which you would expect the embedding model to do better than bag of words even with many labeled texts, and say why.

## Submission

Everything for this homework is in the folder assignments/hw5/. Commit and push the whole folder to your GitHub repository. Your results must come from the code that you submit.

| File | Who writes it |
|---|---|
| quiz.json | **You**: the quiz answers that you type on your local course site |
| main.py | **You**: your code |
| report.md | **You**: your answers to the questions |
| results.json | The program: the results of the tasks |
| results.md | The program: the tables |

The program also saves the models and embeddings in the folder embeddings. It is large, so Git ignores it, and you do not submit it. Do not commit your .env file. Submissions containing an API key lose points, and the key must be revoked.

:::tip
Do not change the files that the program writes. If you change your code, run the task again.
:::

## Rubric

* Concept Quiz (2.5 points)
* Task 1: Pieces of New Words (2.5 points)
  * `gpt_pieces()` is correct. (0.3)
  * `bpe_pieces()` is correct. (0.6)
  * `word_vectors()` is correct. (0.6)
  * Answer (1)
* Task 2: Number of Merges (2 points)
  * `neighbor_score()` is correct. (0.6)
  * At least three numbers of merges are compared. (0.4)
  * Answer (1)
* Task 3: Your Vectors vs. an Embedding Model (2 points)
  * `text_vectors()` is correct. (0.4)
  * `classify()` is correct. (0.6)
  * Answer (1)

## References

1. Program: [assignments/hw5/main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw5/main.py).
2. The Oz books by L. Frank Baum, from Project Gutenberg (see [Homework 2](../tokenization/homework#references)).
3. [Enriching Word Vectors with Subword Information](https://arxiv.org/abs/1607.04606) (fastText), Bojanowski et al., TACL, 2017.
4. [text-embedding-3-small](https://developers.openai.com/api/docs/models/text-embedding-3-small), OpenAI documentation.
5. [tiktoken](https://github.com/openai/tiktoken), OpenAI.
