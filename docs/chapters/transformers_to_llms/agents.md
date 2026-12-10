---
title: Agents
---

# Agents

## From Answering to Acting

An LLM by itself only produces text. It cannot look up today's weather or run a program. An **agent** is a model that is given **tools** for such actions and uses them to complete a task. A tool can be a web search, a calculator, a code runner, or access to files.

## How a Model Uses a Tool

The model never runs a tool itself. It writes a request in an agreed format, a program carries out the request, and the result is added to the input. The model then continues from there.

```text
User: Do I need an umbrella in Atlanta tomorrow?
Model: [use tool] weather(city="Atlanta", day="tomorrow")
Tool: 80% chance of rain
Model: Yes, take an umbrella. There is an 80% chance of rain tomorrow.
```

## The Agent Loop

Larger tasks take many steps. The agent repeats a loop until the task is done:

1. Decide what to do next.
2. Use a tool.
3. Read the result.

For example, an agent asked to fix a bug may read the code, change it, run the tests, and try again if they fail.

## What Can Go Wrong

* **Errors add up**: a wrong step early on can mislead all the steps after it.
* **Actions have consequences**: deleting a file or sending an email is harder to undo than a wrong answer. Such actions should require a person's approval.
* **Untrusted input**: a web page or document may contain text written to look like instructions, and the agent may follow it. This is called **prompt injection**.

## References

* [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629), Yao et al., ICLR 2023.
* [Toolformer: Language Models Can Teach Themselves to Use Tools](https://arxiv.org/abs/2302.04761), Schick et al., NeurIPS 2023.
* [Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection](https://arxiv.org/abs/2302.12173), Greshake et al., AISec 2023.
