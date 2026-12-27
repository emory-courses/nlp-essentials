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

This homework is due on Monday, February 8, 2027, at 2:30 PM. Finish your runs at least a day earlier, because Task 6 needs the charges of the day before.

This homework has two parts: a concept quiz on the sections of this chapter, and a programming assignment in which you improve a small LLM program step by step.

## Quiz

Answer all 14 questions (Q1 to Q14) that appear throughout the sections of this chapter. Use the example discussed in class for each question: a correct answer without it receives only partial or no credit.

## Programming

You are given a program that reads announcements like the one below and asks an LLM to turn each one into a record. At first, it makes many mistakes. In six short tasks, you improve it one step at a time, and see what each step does to its accuracy and its cost.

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
2. On the OpenAI platform, [create a project](https://help.openai.com/en/articles/9186755-managing-projects-in-the-api-platform) for this homework and an API key in it, and put the key in your .env file. Use this key only for this homework, so that you can see its cost in Task 6.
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

3. **Look:** The program prints every wrong value, and then a table that compares all the setups you have run so far. To see only the table, run the program without a name. The costs in it are 0 until you write `cost()` in Task 4; you do not need to run the earlier setups again.
4. **Answer:** Write your answer to the question of the task in assignments/hw1/report.md, in 2-3 sentences. Use an example from your own results; an answer without one does not receive full credit.

Write your code only in the places marked `TODO`. Each setup is an object of `Setup`, a [data class](https://docs.python.org/3/library/dataclasses.html), which is a short way to write a class that only holds values.

### Task 1: Structured Output

The class `AllRequired` describes a record in which every field must have a value. Run `all_required`, and look at the list "Fields that should be empty" to see what the model wrote in them.

Then complete the class `EmptyAllowed`. It has the same fields in the same order, but each of them can also be `None`; for example, `str | None` is the type of a field that is either a string or empty. Run `empty_allowed`, and check whether the list has changed.

**Question:** Choose a field that should be empty. What did the model write there with `all_required`, and why did it not leave the field empty?

### Task 2: Prompting

Most of the remaining errors come from the prompt, which does not say what you want in each field. Write `CLEAR_PROMPT`, which explains the 8 fields, the form of the dates and times, and when to leave a field empty. Do not put solved examples in it. Run `clear_prompt`, improve your prompt if you like, and then run `examples`.

**Question:** Give one error that your clear prompt fixed and one that is still there with the examples. Why did better instructions not fix the second one?

### Task 3: Reasoning

So far, the model has answered without reasoning. Run `reasoning`, and compare it with `examples`.

**Question:** Which fields did reasoning improve the most? Why those, and not the location or the start time?

### Task 4: Prompt Caching

Complete the function `cost()`, which calculates the cost of a number of tokens in US dollars. Use the equation in [Cost](prompt-caching#cost) for the input, and add the output. The prices are in `PRICES`. Then run `announcement_first`, and compare it with `reasoning`.

**Question:** Compare the cached tokens and the cost of `reasoning` and `announcement_first`. Why do they differ, although both send the same text?

### Task 5: Model Choice

GPT-6.1 Terra charges 10 times as much as GPT-6 Luna for ordinary input and for output. Run `terra` and `terra_reasoning`. With `examples` and `reasoning`, you now have both models with and without reasoning. The table shows the cost of 45 requests.

**Question:** Suppose that it costs \$0.50 to fix a wrong record by hand. Would you use Luna or Terra, with or without reasoning, for 1,000 announcements? Support your choice with the cost of the model and of the corrections.

### Task 6: Cost

The last table of the program shows the total cost of each model, calculated by your `cost()` function. It includes every run, even those you repeated. Compare it with what OpenAI charged you: open the [Analytics](https://platform.openai.com/analytics/usage) of your project, and find the cost of each model on the Spend page. Recent requests can take some time to appear, so check the day after your last run.

**Question:** Do the two costs match? If not, what is the most likely reason?

## Submission

Everything for this homework is in the folder assignments/hw1/. Commit and push the whole folder to your GitHub repository.

| File | Who writes it |
|---|---|
| quiz.json | **You**: the quiz answers that you type on your local course site |
| main.py | **You**: your code |
| report.md | **You**: your answers to the six questions |
| runs/ | The program: the answers of the model for the 8 setups |
| results.md | The program: the tables |
| ledger.jsonl | The program: the tokens used by all your runs |

Do not commit your .env file. Submissions containing an API key lose points, and the key must be revoked.

:::tip
Do not change the files that the program writes, even if the results are not what you expected.
:::

## Rubric

* Concept Quiz (3 points)
* Task 1: Structured Output (1 point)
  * `EmptyAllowed` is correct. (0.3)
  * Both setups are complete. (0.2)
  * Answer (0.5)
* Task 2: Prompting (1 point)
  * Your clear prompt also works on announcements that are not in the data. (0.3)
  * Both setups are complete. (0.2)
  * Answer (0.5)
* Task 3: Reasoning (1 point)
  * The setup is complete. (0.5)
  * Answer (0.5)
* Task 4: Prompt Caching (1 point)
  * `cost()` is correct, and the setup is complete. (0.5)
  * Answer (0.5)
* Task 5: Model Choice (1 point)
  * Both setups are complete. (0.5)
  * Answer (0.5)
* Task 6: Cost (1 point)
  * The table has the calculated and the charged costs. (0.5)
  * Answer (0.5)

## References

1. Program: [assignments/hw1/main.py](https://github.com/emory-courses/nlp-essentials/blob/main/assignments/hw1/main.py).
2. [Pricing](https://developers.openai.com/api/docs/pricing), OpenAI documentation.
3. [Spend limits](https://developers.openai.com/api/docs/guides/spend-limits), OpenAI documentation.
4. [Managing projects in the API platform](https://help.openai.com/en/articles/9186755-managing-projects-in-the-api-platform), OpenAI Help Center.
5. [Reviewing API usage and costs](https://help.openai.com/en/articles/10478918-reviewing-api-usage-and-costs), OpenAI Help Center.
6. [dataclasses: Data Classes](https://docs.python.org/3/library/dataclasses.html), Python documentation.
