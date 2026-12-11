---
title: How LLMs Are Built
---

# How LLMs Are Built

## How a Model Learns

A model starts with random parameters, so its predictions are no better than guesses. It learns by repeating a simple cycle:

1. Take a piece of real text and hide the next token.
2. Let the model assign a probability to every possible token.
3. Look at the real token.
4. Adjust the parameters so that the real token becomes a little more probable.

For example, given "The students brainstormed trailblazing", the parameters are adjusted to raise the probability of "ideas" if that is what the text says. After this is repeated an enormous number of times, the model predicts text well. This process is called **training**.

## Stages of Training

LLMs are typically built in stages:

1. **Pretraining**: the model learns to predict the next token on a very large collection of text. No one labels the data; the next token in the text is the answer.
2. **Instruction tuning**: the model is trained further on examples of instructions paired with good responses, so that it follows requests instead of merely continuing them.
3. **Learning from feedback**: people (or other models) compare alternative responses, and the model is adjusted to produce the preferred kind more often.

Some models are also trained to produce intermediate steps before the final answer. These are called **reasoning models**. The intermediate steps take extra time and are billed as output.

## What Goes Wrong

* **Hallucination**: the model states something false with the same fluency as something true.
* **Knowledge cutoff**: the model knows nothing about events after its training data was collected, unless that information is given in the input.
* **Variation**: the same input can produce different outputs.
* **Context limit**: there is a maximum number of tokens the model can read at once, called the **context window**.

<Quiz topic="large_language_models" id="Q7">

**Q7**: Which of these four problems could be reduced by adding more information to the input, and which could not?

</Quiz>

## References

* [Attention Is All You Need](https://arxiv.org/abs/1706.03762), Vaswani et al., NeurIPS 2017.
* [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165), Brown et al., NeurIPS 2020.
* [Training Language Models to Follow Instructions with Human Feedback](https://arxiv.org/abs/2203.02155), Ouyang et al., NeurIPS 2022.
* [Improving Language Understanding by Generative Pre-Training](https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf), Radford et al., 2018.
