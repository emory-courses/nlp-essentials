---
title: "HW0: Getting Started"
sidebar_label: Homework
points:
  total: 1
status: done
---

# Homework

## Task: Getting Started

In this homework, you will install a Python package, finish and run a small test program, answer a quiz question about its output, and submit your work through your GitHub repository.


### Package Installation

Once you complete the [course setup](course-setup):

1. Open a terminal in VS Code, and confirm that its prompt begins with `(.venv)`.
2. Update [pip](https://pypi.org/project/pip/) to the latest version (if necessary):

   ```bash
   python -m pip install --upgrade pip
   ```

3. Install [setuptools](https://pypi.org/project/setuptools/), version 80 or earlier, because the ELIT Tokenizer needs its `pkg_resources` module, which newer versions removed:

   ```bash
   pip install "setuptools<81"
   ```

4. Install the [ELIT Tokenizer](https://github.com/emorynlp/elit-tokenizer):

   ```bash
   pip install elit_tokenizer
   ```

5. You will know the installation is successful when you see "_Successfully installed ..._" messages for each package in the terminal output.

### Test Program

Your copy of the course repository already contains a partial test program, [src/homework/getting_started.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/homework/getting_started.py). It defines a short text and imports the ELIT Tokenizer you just installed, but it does not tokenize anything yet.

1. Open **src/homework/getting_started.py** in VS Code.
2. Copy the following code and paste it in place of the `# TODO` line, keeping the same indentation:

   ```python showLineNumbers
   tokenizer = EnglishTokenizer()
   sentence = tokenizer.decode(text)
   print(sentence.tokens)
   print(sentence.offsets)
   ```

3. Save the file and run the program:

   1. Click the `[Run Python File]` button at the top right of the editor, or
   2. Run `python -m src.homework.getting_started` in the terminal.

:::tip
You may see a `UserWarning` about `pkg_resources` above the output. It is harmless; the program prints two more lines below it, the tokens and their offsets.
:::

### Quiz

Copy the two lines of output that the program printed in the terminal (the tokens and the offsets, not the warning), and paste them into the box below the question on your local course site. What you paste (or type) is saved automatically in your local **quizzes/getting_started.json**, which needs to be committed and pushed to your GitHub repository.

<Quiz topic="getting_started" id="Q1">

**Q1**: Paste the two lines (tokens and offsets) that the program printed to the terminal.

</Quiz>

:::tip
The answer box appears only on your local course site, not on the public one. If you do not see it, run `python scripts/course_site.py` in the VS Code terminal and open the page from there.
:::

### Commit & Push

1. Confirm that your [**.gitignore**](https://github.com/emory-courses/nlp-essentials/blob/main/.gitignore) file, which came with the course repository, excludes at least the following:

   ```bash
   .venv/
   .env
   .site/
   __pycache__/
   ```

2. Open the `[Source Control]` view in VS Code and stage your changed files by clicking `+` next to each one.
3. Write a descriptive commit message (e.g., "Initial setup and tokenizer test"), click `[Commit]`, and then click `[Sync Changes]` to push to your GitHub repository.
4. Make sure **src/homework/getting_started.py** and **quizzes/getting_started.json** are among the files you commit.
5. Verify your submission:
   1. Visit your GitHub repository in a web browser.
   2. Confirm that all files are properly present and contain the correct content.
6. Submit the URL of your repository (`https://github.com/USERNAME/nlp-essentials`) on Canvas, so that we can match it to your name. Without it, we cannot grade your work, and you will receive 0 for this homework.

Once your homework is graded, your results are added to your GitHub repository as **results/hw0.md**, with the score and feedback for each item. Click `[Sync Changes]` in VS Code to download the file.

## Rubric

* **GitHub Setup** (0.3 points):
  * The repository is private.
  * All instructors are added as collaborators.
  * The repository is a copy of the course repository (the course files are present).
* **Submission** (0.3 points):
  * **src/homework/getting_started.py** is updated, committed and pushed to GitHub.
  * **quizzes/getting_started.json** is created, committed and pushed to GitHub.
  * **.venv/**, **.env**, **.site/**, and **\_\_pycache\_\_/** are not committed.
* **Test Program Output** (0.4 points):
  * The tokens line is correct, pasted as printed in the Q1 answer.
  * The offsets line is correct, pasted as printed in the Q1 answer.
