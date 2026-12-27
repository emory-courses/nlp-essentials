---
title: "HW1: Large Language Models"
status: done
sidebar_label: Homework
points:
  quiz: 3
  programming: 6
  total: 9
---

# Homework

This homework is due on Monday, February 8, 2027, at 2:30 PM.

This homework has two parts: a concept quiz on the sections of this chapter, and a programming assignment in which you improve a small LLM program step by step.

## Quiz

Answer all 14 questions (Q1 to Q14) that appear throughout the sections of this chapter. Use the example discussed in class for each question: a correct answer without it receives only partial or no credit.

## Programming

You are given a program that reads announcements like the one below and asks an LLM to turn each one into a record. At first, it makes many mistakes. In five short tasks, you improve it one step at a time, and see what each step does to its accuracy and its cost.

You may use AI tools to help with the code, but write the answers to the questions yourself, from your own results.

> Posted: January 25, 2027. Beginner pottery meets every Tuesday from February 2 through March 2, 6 to 7:30 pm, in Visual Arts Building 120. The fee is \$12 per meeting. Register by January 29.

The correct record for this announcement has the following 8 fields:

| Field | Meaning | Correct value |
|---|---|---|
| `first_date` | Day of the first meeting | `"2027-02-02"` |
| `last_date` | Day of the last meeting | `"2027-03-02"` |
| `meetings` | How many times the group meets | `5` |
| `start_time` | When a meeting starts, on a 24-hour clock | `"18:00"` |
| `end_time` | When a meeting ends, on a 24-hour clock | `"19:30"` |
| `location` | Name of the place, with the room if there is one | `"Visual Arts Building 120"` |
| `total_fee` | What a person who attends every meeting pays in total, in dollars (`0` if it is free) | `60` |
| `register_by` | Last day to register | `"2027-01-29"` |

If an announcement does not say something, such as a last day to register, the field must be empty, which is `None` in Python and `null` in JSON. A record is correct only if all 8 fields are correct.

### Getting Started

1. Get the latest course files, as described in [Course Updates](/chapters/getting_started/course-updates). In [assignments/hw1/](https://github.com/emory-courses/nlp-essentials/tree/main/assignments/hw1), you should see [main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw1/main.py) (the program) and [report.md](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw1/report.md) (the questions to answer). The announcements are in [dat/event_series/](https://github.com/emory-courses/nlp-essentials/tree/main/dat/event_series): 15 to test on and 6 to use as examples, all with their correct records.
2. On the OpenAI platform, [create a project](https://help.openai.com/en/articles/9186755-managing-projects-in-the-api-platform) for this homework and an API key in it, and put the key in your .env file.
3. In the settings of the project, set a [monthly spend limit](https://developers.openai.com/api/docs/guides/spend-limits) of \$2 and turn on the hard limit.

:::tip
Running everything once costs about \$0.10. The smallest amount of credits you can buy from OpenAI is \$5.
:::

### How the Program Works

The program has 8 versions, called setups, and each one changes one thing. They are listed in `SETUPS`:

| Task | Setup | What it does |
|:---:|---|---|
| 1 | `all_required` | Sends a vague prompt, and the model must fill in every field |
| 1 | `empty_allowed` | The same, but the model can leave a field empty |
| 2 | `clear_prompt` | Uses your clear prompt instead of the vague one |
| 2 | `examples` | Adds 6 solved examples to your prompt |
| 3 | `reasoning` | Turns on reasoning with a low effort |
| 4 | `announcement_first` | Like `reasoning`, but sends the announcement before the prompt instead of after it |
| 5 | `terra` | Like `examples`, but uses GPT-6.1 Terra instead of GPT-6 Luna |
| 5 | `terra_reasoning` | Like `reasoning`, but uses GPT-6.1 Terra |

For each setup:

1. **Predict:** In `SETUPS`, replace its `None` with the number of records, from 0 to 15, that you expect to be correct. Wrong predictions do not lose points.
2. **Run:** Give the name of the setup in the terminal. The program sends all 15 announcements 3 times, because the answers can change from run to run:

   ```bash
   python -m assignments.hw1.main all_required
   ```

3. **Look:** The program prints every wrong value, and then a table that compares all the setups you have run so far. To see only the table, run the program without a name.
4. **Answer:** Write your answer to the question of the task in assignments/hw1/report.md, in 2-3 sentences. Use an example from your own results; an answer without one does not receive full credit.

Write your code only in the places marked `TODO`. Each setup is an object of `Setup`, a [data class](https://docs.python.org/3/library/dataclasses.html), which is a short way to write a class that only holds values.

### Task 1: Structured Output

The class `AllRequired` describes a record in which every field must have a value. Run `all_required`, and look at the list "Fields that should be empty" to see what the model wrote in them.

Then complete the class `EmptyAllowed`. It has the same fields in the same order, but each of them can also be `None`; for example, `str | None` is the type of a field that is either a string or empty. Run `empty_allowed`, and check whether the list has changed.

**Question:** Choose a field that should be empty. What did the model write there with `all_required`, and why did it not leave the field empty?

### Task 2: Prompting

Most of the remaining errors come from the prompt, which does not say what you want in each field. Write `CLEAR_PROMPT`, which explains the 8 fields, the form of the dates and times, and when to leave a field empty. Do not put solved examples in it. Run `clear_prompt`, and improve your prompt if you like. When you are done with it, run `examples`. All later setups use the same prompt, so if you change it afterwards, run `clear_prompt` and every setup after it again.

**Question:** Give one wrong value that `clear_prompt` fixed and one that `examples` still gets wrong. Why did your instructions and the solved examples not fix the second one?

### Task 3: Reasoning

So far, the model has answered without reasoning. Run `reasoning`, and compare it with `examples`.

**Question:** Which fields does `reasoning` get right more often than `examples`? Why does reasoning help with those fields, but not with the location or the start time?

### Task 4: Prompt Caching

Run `announcement_first`, and compare it with `reasoning`. The table shows the average numbers of input and cached tokens per request, and the cost of all 45 requests. The program calculates the cost with the equation in [Cost](prompt-caching#cost), plus the cost of the output.

**Question:** Compare the cached tokens and the cost of `reasoning` and `announcement_first`. Why do they differ, although both send the same text?

### Task 5: Model Choice

GPT-6.1 Terra charges 10 times as much as GPT-6 Luna for ordinary input and for output. Run `terra` and `terra_reasoning`. With `examples` and `reasoning`, you now have both models with and without reasoning. The table shows the cost of 45 requests.

**Question:** Suppose that it costs \$0.50 to fix a wrong record by hand. Would you use Luna or Terra, with or without reasoning, for 1,000 announcements? Support your choice with the cost of the model and of the corrections.

## Submission

Everything for this homework is in the folder assignments/hw1/. Commit and push the whole folder to your GitHub repository. Your results must come from the code that you submit.

| File | Who writes it |
|---|---|
| quiz.json | **You**: the quiz answers that you type on your local course site |
| main.py | **You**: your code |
| report.md | **You**: your answers to the five questions |
| runs/ | The program: the answers of the model for the 8 setups |
| results.md | The program: the tables |

Do not commit your .env file. Submissions containing an API key lose points, and the key must be revoked.

:::tip
Do not change the files that the program writes, even if the results are not what you expected. If you change your code, run the setups that use it again.
:::

## Rubric

* Concept Quiz (3 points)
* Task 1: Structured Output (1 point)
  * `EmptyAllowed` is correct. (0.3)
  * Both setups are complete. (0.2)
  * Answer (0.5)
* Task 2: Prompting (2 points)
  * Your clear prompt also works on announcements that are not in the data. (1)
  * Both setups are complete. (0.5)
  * Answer (0.5)
* Task 3: Reasoning (1 point)
  * The setup is complete. (0.5)
  * Answer (0.5)
* Task 4: Prompt Caching (1 point)
  * The setup is complete. (0.5)
  * Answer (0.5)
* Task 5: Model Choice (1 point)
  * Both setups are complete. (0.5)
  * Answer (0.5)

## References

1. Program: [assignments/hw1/main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw1/main.py).
2. [Pricing](https://developers.openai.com/api/docs/pricing), OpenAI documentation.
3. [Spend limits](https://developers.openai.com/api/docs/guides/spend-limits), OpenAI documentation.
4. [Managing projects in the API platform](https://help.openai.com/en/articles/9186755-managing-projects-in-the-api-platform), OpenAI Help Center.
5. [dataclasses: Data Classes](https://docs.python.org/3/library/dataclasses.html), Python documentation.
