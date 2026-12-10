---
title: Following Instructions
---

# Following Instructions

## One Model, Many Tasks

Before LLMs, a model was usually built for one task: one model translated, another classified sentiment, and each needed its own training data. A large pretrained model can instead be told what to do in its input.

| Instruction | Response |
|---|---|
| Translate into French: "The students brainstormed trailblazing ideas." | Les étudiants ont imaginé des idées novatrices. |
| Is this review positive or negative? "A warm, funny, engaging film." | Positive |
| List the verbs in: "The students brainstormed trailblazing ideas." | brainstormed |

## Training to Follow Instructions

A pretrained model only continues text. Given a question, it may answer it, or it may continue with more questions. Two more stages of training turn it into an assistant:

1. **Instruction tuning**: the model is trained on examples of instructions paired with good responses.
2. **Learning from feedback**: people (or other models) compare alternative responses, and the model is adjusted to produce the preferred kind more often.

## From Predicting to Answering

After this training, the model still predicts one token at a time. A conversation is simply a piece of text to be continued:

```text
User: What is the capital of Georgia, the U.S. state?
Assistant:
```

The model predicts the token that comes after "Assistant:", then the one after that, until it produces the token that marks the end. The likely continuation is now an answer to the question.

This also explains why a model can state false things: it produces what is likely, which is not always what is true.

## References

* [Finetuned Language Models Are Zero-Shot Learners](https://arxiv.org/abs/2109.01652), Wei et al., ICLR 2022.
* [Training Language Models to Follow Instructions with Human Feedback](https://arxiv.org/abs/2203.02155), Ouyang et al., NeurIPS 2022.
* [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://arxiv.org/abs/2305.18290), Rafailov et al., NeurIPS 2023.
