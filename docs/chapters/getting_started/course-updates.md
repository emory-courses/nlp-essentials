---
title: Course Updates
status: done
---

# Course Updates

A **course update** is a change to the starter code, data or scripts after you made your copy of the course repository. You need this page only when an instructor announces an update or a homework asks you to get the latest files. The course pages and quiz questions do not need it, because they are updated each time you start the course site.

## Get Updates

1. Commit your work, as in [Homework 0](homework#commit--push).
2. Open the Command Palette, run *Tasks: Run Task*, and select *Get course updates*.
3. Read the message in the terminal:
   * If it lists the updated files, click *Sync Changes* in the *Source Control* view to save them to your GitHub repository.
   * If it says that you already have the latest course files, there is nothing else to do.
   * If it says that nothing was changed, follow the instructions in the message, or see [Conflicts](#conflicts) if you and the course changed the same part of a file.

The task runs this script, which you can also run in the terminal:

```bash
python scripts/get_updates.py
```

An update never replaces your work: it only adds the changes made by the course.

## Conflicts

A **conflict** occurs when you and the course both changed the same part of a file, so Git cannot tell which version is right. The script then lists the files and leaves your copy as it was. To get the rest of the update and keep your version of those parts, run:

```bash
python scripts/get_updates.py --keep-mine
```

Then compare each listed file with its latest version in the [course repository](https://github.com/emory-courses/nlp-essentials), and make any change that you still need by hand. If the script still cannot add the update, ask an instructor for help.

## References

1. Source: [scripts/get_updates.py](https://github.com/emory-courses/nlp-essentials/blob/main/scripts/get_updates.py).
1. [Merge conflicts](https://docs.github.com/en/pull-requests/reference/merge-conflicts): why Git cannot always combine two changes.
