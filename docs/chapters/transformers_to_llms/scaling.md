---
title: Scaling Up
---

# Scaling Up

## Pretraining

A Transformer first learns to predict missing or upcoming tokens in a very large collection of text. No one has to label the data, because the text itself provides the answers. This step is called **pretraining**.

Pretrained Transformers come in three designs:

| Design | How it works | Example |
|---|---|---|
| Encoder only | Reads a whole text and represents it, for tasks such as classification and search | BERT |
| Decoder only | Extends a text one token at a time | Llama |
| Encoder-decoder | Reads an input, then writes an output | T5 |

Most LLMs whose designs are public are **decoder only**: the input and the output form one sequence, which the model keeps extending.

## Bigger Models, More Data

Predictions improve steadily as the model, the data, and the computation grow together. These trends are called **scaling laws**.

| Model | Year | Parameters |
|---|:---:|---:|
| BERT (Google) | 2018 | 340 million |
| T5 (Google) | 2019 | 11 billion |
| GPT-3 (OpenAI) | 2020 | 175 billion |
| PaLM (Google) | 2022 | 540 billion |
| Llama 3.1, largest version (Meta) | 2024 | 405 billion |

Bigger is not automatically better. A smaller model trained on more data can outperform a larger one.

## New Abilities

A large enough model can often perform a task after seeing only a few examples of it in the input, without any change to its parameters. This is called **few-shot learning**.

## References

* [BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding](https://arxiv.org/abs/1810.04805), Devlin et al., NAACL 2019.
* [Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer](https://arxiv.org/abs/1910.10683), Raffel et al., JMLR 2020.
* [Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361), Kaplan et al., 2020.
* [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165), Brown et al., NeurIPS 2020.
* [Training Compute-Optimal Large Language Models](https://arxiv.org/abs/2203.15556), Hoffmann et al., NeurIPS 2022.
* [PaLM: Scaling Language Modeling with Pathways](https://arxiv.org/abs/2204.02311), Chowdhery et al., 2022.
* [The Llama 3 Herd of Models](https://arxiv.org/abs/2407.21783), Grattafiori et al., 2024.
