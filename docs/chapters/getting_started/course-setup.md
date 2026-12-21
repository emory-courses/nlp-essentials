---
title: Course Setup
status: done
---

# Course Setup

This guide sets up everything you need for this course: Python, Git, Visual Studio Code, and your own copy of the course repository. It also shows how to run the course site.

## Python

Install [Python](https://www.python.org/downloads/) **3.15** and keep the default options. This course uses this version, so do not use an earlier or later one. Take some time to familiarize yourself with its [new features](https://docs.python.org/3/whatsnew/).

## Git

1. Install [Git](https://git-scm.com/downloads), keeping the default options. It tracks changes in your files.
2. Create a [GitHub](https://github.com/) account (if you do not already have one). As a student, you can get [GitHub Pro](https://docs.github.com/en/get-started/learning-about-github/githubs-plans#github-pro) features for free through the [GitHub Student Developer Pack](https://education.github.com/pack).
3. Create your own copy of the course repository:
   1. Click `[+]` at the top right of GitHub, and select `[Import repository]`.
   2. Enter `https://github.com/emory-courses/nlp-essentials.git` as the URL of the source repository.
   3. Name the repository "**nlp-essentials**", set its visibility to **Private**, and begin the import. Wait for it to finish before you continue.

   :::danger
   Do not use the `[Fork]` button on GitHub. A fork of a public repository cannot be made private, so everyone could see your code and quiz answers.
   :::

4. Add the instructors to your repository:
   1. Go to `[Settings]` in your repository, and select `[Collaborators]`.
   2. Click `[Add people]`, and enter the GitHub username of each instructor, listed in the "Instructors" section of the [Syllabus](syllabus).
   3. Send each invitation, and verify that all instructors have been added.

## VS Code

1. Install [Visual Studio Code](https://code.visualstudio.com/) (VS Code), the editor used in this course.
2. Open VS Code (restart it if it was open while you installed Python or Git), and then open the Command Palette with `Ctrl+Shift+P` (macOS: `Cmd+Shift+P`).
3. Run **Git: Clone**, select **Clone from GitHub**, and sign in to GitHub when asked.
4. Select your own **nlp-essentials** repository (`USERNAME/nlp-essentials`, where `USERNAME` is your GitHub username), not the course repository.
5. Choose the folder where you keep your course work, and click **Open** when VS Code offers to open the cloned repository. Choose to trust the authors if asked.

   :::tip
   Later, you can reopen it with `[File] > [Open Folder]`. Always open the **nlp-essentials** folder, not one inside it.
   :::

6. Set up Python:
   1. Install the **Python** extension: open the Extensions view with `Ctrl+Shift+X` (macOS: `Cmd+Shift+X`), search for "Python", and click **Install** on the one named exactly **Python**, by Microsoft. It also installs the related extensions, such as Pylance. You can skip this if you already accepted VS Code's offer to install it.
   2. Open the Command Palette.
   3. Run **Python: Create Environment**, select **Venv**, and then select your Python 3.15 interpreter.
   4. Open a new terminal. Its prompt should begin with `(.venv)`.

   :::tip
   On Windows, if the terminal reports that "running scripts is disabled on this system", run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` in it once, then open a new terminal.
   :::

7. Check your setup by running this command in the terminal:

   ```bash
   python scripts/check_setup.py
   ```

   Each line marked `[FIX]` tells you how to fix it. Run the check again until it reports that you are all set.

8. Run the course site with this command:

   ```bash
   python scripts/course_site.py
   ```

   It downloads the latest course pages, and your browser opens them at [http://localhost:3000/nlp-essentials/](http://localhost:3000/nlp-essentials/). To stop it, press `Ctrl+C` in the terminal.

   :::tip
   The course pages and questions are updated each time you start the course site. Before starting each assignment, run **Tasks: Run Task** from the Command Palette and select **Get course updates**, so that you also have the latest starter code and data.
   :::

## References

1. [Git](https://docs.github.com/en/get-started/using-git/about-git): a version control system for tracking changes in files.
1. [Virtual environments](https://code.visualstudio.com/docs/python/environments): isolated Python environments in VS Code.
