---
title: Homework
description: 'HW0: Getting Started'
---

# Homework

## Environmental Setup

In this assignment, you will:

1. Complete the course setup.
2. Install a Python package using pip within a virtual environment.
3. Run a test program to verify the installation and environment configuration.
4. Answer a quiz question on your local course site.
5. Commit and push changes to your GitHub repository.

### 1-2. Package Installation

Once you complete the [course setup](course-setup):

1. Open a terminal in VS Code, and confirm that its prompt begins with `(.venv)`.
2. Update [pip](https://pypi.org/project/pip/) to the latest version (if necessary):

   ```bash
   python -m pip install --upgrade pip
   ```

3. Install [setuptools](https://pypi.org/project/setuptools/) (if necessary):

   ```bash
   pip install setuptools
   ```

4. Install the [ELIT Tokenizer](https://github.com/emorynlp/elit-tokenizer):

   ```bash
   pip install elit_tokenizer
   ```

5. You will know the installation is successful when you see "_Successfully installed ..._" messages for each package in the terminal output.

### Test Program

Your copy of the course repository already contains the test program, [**src/homework/getting_started.py**](https://github.com/emory-courses/nlp-essentials/blob/main/src/homework/getting_started.py). It tokenizes a short text with the ELIT Tokenizer you just installed.

1. Open **src/homework/getting_started.py** in VS Code and read through the code.
2. Run the program:

   1. Click the `[Run Python File]` button at the top right of the editor, or
   2. Run `python -m src.homework.getting_started` in the terminal.

3. Verify the output; your program is working correctly if you see this output:

   ```
   ['Emory', 'NLP', 'is', 'a', 'research', 'lab', 'in', 'Atlanta', ',', 'GA', '.', 'It', 'was', 'founded', 'by', 'Jinho', 'D.', 'Choi', 'in', '2014', '.', 'Dr.', 'Choi', 'is', 'a', 'professor', 'at', 'Emory', 'University', '.']
   [(0, 5), (6, 9), (10, 12), (13, 14), (15, 23), (24, 27), (28, 30), (31, 38), (38, 39), (40, 42), (42, 43), (44, 46), (47, 50), (51, 58), (59, 61), (62, 67), (68, 70), (71, 75), (76, 78), (79, 83), (83, 84), (85, 88), (89, 93), (94, 96), (97, 98), (99, 108), (109, 111), (112, 117), (118, 128), (128, 129)]
   ```

### Quiz

Write your answers in the boxes below each question on your local course site, which you run as described in [Course Setup](course-setup). Your answers are saved as you type to **quizzes/getting_started.json**. The boxes do not appear on the public site.

Saving the file does not submit it. Commit and push it together with the rest of your homework.

<Quiz topic="getting_started" id="Q1">

**Q1**: Why do we install packages inside a virtual environment instead of installing them globally on your computer?

</Quiz>

<Quiz topic="getting_started" id="Q2">

**Q2**: What is the difference between committing your changes and pushing them?

</Quiz>

### Commit & Push

1. Confirm that your **.gitignore** file, which came with the course repository, excludes at least the following:

   ```bash
   .venv/
   .env
   /src/__pycache__/
   /src/*/__pycache__/
   ```

2. Open the `[Source Control]` view in VS Code and stage your changed files by clicking `+` next to each one.
3. Write a descriptive commit message (e.g., "Initial setup and tokenizer test"), click `[Commit]`, and then click `[Sync Changes]` to push to your GitHub repository.
4. Make sure **quizzes/getting_started.json** is among the files you commit.
5. Verify your submission:
   1. Visit your GitHub repository in a web browser.
   2. Confirm that all files are properly present and contain the correct content.

## Rubric

* **GitHub Setup** (0.2 points):
  * Private repository created.
  * All instructors added as collaborators.
* **Project Organization** (0.2 points):
  * Correct directory structure.
  * No unnecessary files committed
* **Version Control** (0.3 points):
  * All required files committed and successfully pushed to GitHub.
  * Content of the files are correct.
* **Code Implementation** (0.3 points):
  * The program executes without errors.
  * Produces correct tokenizer output.
