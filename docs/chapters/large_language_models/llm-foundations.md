---
title: LLM Foundations
status: done
---

# LLM Foundations

A language model predicts what comes next in a piece of text. A **large language model** (LLM) is a language model with billions of adjustable parameters, learned from a massive amount of text.

:::tip
This page follows one sentence, "_The students brainstormed trailblazing ideas._", through the ideas that led to LLMs. Each step except the last ends with a question, and the rest of the book answers these questions in detail.
:::

## Text into Tokens {#text-into-tokens}

<span className="chapter-tag">[→ Tokenization](/chapters/tokenization/overview)</span>

The pieces that a language model reads are not necessarily words. They are **tokens**, which can be words, pieces of words (subwords), or punctuation marks. For example, our sentence can be split as follows:

![The sentence split into nine tokens, with "brainstormed" divided into two and "trailblazing" into three](/img/large_language_models/tokenization.svg)

Tokens are learned from how often characters appear next to each other in a large amount of text. "_brainstormed_" splits into "_brainstorm_" + "_ed_", as the structure of the word would suggest, but "_trailblazing_" splits into "_trail_" + "_bl_" + "_azing_". Common words such as "_students_" stay whole (even though grammatically they would split into "_student_" + "_s_").

<Quiz hw="hw1" id="Q1">

**Q1** (0.2 pts): What are the benefits of splitting text into tokens like these instead of using whole words?

</Quiz>

## Tokens into Probabilities {#tokens-into-probabilities}

<span className="chapter-tag">[→ Language Models](/chapters/language_models/overview)</span>

A **language model** looks at the tokens so far and assigns a probability to every token that could come next. The simplest way to get these probabilities is to count. Suppose "The students" appears 100 times in a large amount of text (the numbers are made up for illustration):

![Sentences starting with "The students" are counted by their next token, and each count out of 100 becomes a probability](/img/large_language_models/next-token-probs.svg)

A model built this way is called an **n-gram model**. It works well for short phrases, but most long sequences never appear even in a huge amount of text, so counting tells us nothing about what follows them.

<Quiz hw="hw1" id="Q2">

**Q2** (0.1 pts): Apart from LLMs generating text, in what everyday applications is next-word prediction useful?

</Quiz>

## Probabilities into Text {#probabilities-into-text}

<span className="chapter-tag">[→ Decoding Strategies](/chapters/decoding_strategies/overview)</span>

Probabilities alone do not produce text. A **decoding strategy** selects one token, appends it to the sequence, and repeats the process with new probabilities. The figure shows a few of the choices at each step:

![A graph with one column of token choices per step, where one choice in each column is connected to the next](/img/large_language_models/next-token.svg)

The probability of a sequence is the product of the probabilities of its tokens. The simplest strategy, called **greedy**, always takes the most probable token, but this does not guarantee the most probable sequence. For example, starting from "The":

| Path | Calculation | Probability |
|---|:---:|:---:|
| The → first → thing (greedy) | 0.40 × 0.20 | 0.08 |
| The → students → brainstorm | 0.30 × 0.50 | 0.15 |

<Quiz hw="hw1" id="Q3">

**Q3** (0.2 pts): Is the most probable text always the most desirable output? Why or why not?

</Quiz>

## Text into Vectors {#text-into-vectors}

<span className="chapter-tag">[→ Distributional Semantics](/chapters/distributional_semantics/overview)</span>

A computer calculates with numbers, so text must be turned into lists of numbers, called **vectors**. A vector is also a point in space. A simple way to make one is to mark which words of a vocabulary appear in a sentence (1) and which do not (0):

![Three sentences that differ by one word at a time are turned into vectors of ones and zeros, then drawn as points, where sentences sharing more words are closer](/img/large_language_models/vector-space.svg)

Sentences that share more words are mapped to points that are closer together, so a computer can measure how similar two sentences are by the distance between them. However, these vectors treat "_brainstormed_" and "_shared_" as completely unrelated words, even though their meanings are related.

<Quiz hw="hw1" id="Q4">

**Q4** (0.2 pts): Why is it more challenging to represent text as numbers than to represent images or lab test results as numbers?

</Quiz>

## Tokens into Embeddings {#tokens-into-embeddings}

<span className="chapter-tag">[→ Distributional Semantics](/chapters/distributional_semantics/overview)</span>

To capture meaning better, a neural language model can [learn a vector for each word](https://arxiv.org/abs/1301.3781) from a large amount of text. Such a vector is called an **embedding**. Unlike the vectors above, its numbers are learned from data rather than filled in by checking which words appear. This approach rests on the [**distributional hypothesis**](https://doi.org/10.1080/00437956.1954.11659520): words that appear in similar contexts have similar meanings:

![Several sentences containing "Paris", with the surrounding words highlighted, are used to train a neural network that produces a vector for "Paris"](/img/large_language_models/word2vec.svg)

As a result, words used in similar contexts end up close to each other, and a word can be close to more than one group. "_Paris_" is near "_Seoul_" because both are cities, and near "_France_" because both appear in text about France (the positions are illustrative):

![Paris and Seoul are grouped as cities and France and Korea as countries, while Paris is also grouped with France, and Seoul with Korea](/img/large_language_models/embeddings.svg)

<Quiz hw="hw1" id="Q5">

**Q5** (0.2 pts): Apart from placing similar words close together, what are the benefits of embeddings over vectors of ones and zeros like those above?

</Quiz>

## Embeddings in Context {#embeddings-in-context}

<span className="chapter-tag">[→ Sequence Modeling](/chapters/contextual_encoding/overview)</span>

With embeddings as input, neural networks could turn one sequence into another, such as an English sentence into a French one. In the [**encoder-decoder framework**](https://arxiv.org/abs/1409.3215), an **encoder** reads the input and turns every word into an embedding, and a **decoder** writes the output from them:

![An encoder reads "The students brainstormed trailblazing ideas." and a decoder writes its French translation from the encoder's embeddings](/img/large_language_models/encoder-decoder.svg)

Early encoder-decoder models read one token at a time and squeezed the whole input into a single embedding, so they struggled with long inputs. [**Attention**](https://arxiv.org/abs/1409.0473), which lets a model look back at every input token, was introduced to fix this. The [**Transformer**](https://arxiv.org/abs/1706.03762) then built both the encoder and the decoder around it: each token looks at the other tokens directly, and its embedding changes with its context. In the figure, every word is connected to every word, including itself, and a thicker line means stronger attention (words stand in for tokens, and the weights are made up):

![Every word in the sentence is connected to every word by lines of different thickness](/img/large_language_models/attention.svg)

<Quiz hw="hw1" id="Q6">

**Q6** (0.2 pts): Why are GPUs preferred over CPUs for computing connections like the ones in the figure above?

</Quiz>

## Transformers to Agents {#transformers-to-agents}

<span className="chapter-tag">[→ Towards Agentic AI](/chapters/transformers_to_llms/overview)</span>

A Transformer that is made much larger and [trained in stages](https://arxiv.org/abs/2203.02155) becomes an LLM that can follow instructions. With tools, it can also act:

![Three stages of training, pretraining, instruction tuning, and feedback, followed by an agent that uses tools](/img/large_language_models/llm-stages.svg)

Such a model can be asked to translate, summarize, or answer questions, tasks that used to need separate models. Given tools such as a web search or a code runner, the model can ask to use one, read the result, and continue until the task is done. A model working this way is called an **agent**. In every case, it still produces one token at a time, so what it writes is likely but not always true.

Today's LLMs share these foundations, but they differ in what they can do, what they cost, and whether you can run them yourself. [LLM Comparisons](llm-comparisons) looks at how to choose among them.

## References

1. [Distributional Structure](https://doi.org/10.1080/00437956.1954.11659520), Harris, Word, 10(2-3), 1954.
2. [Efficient Estimation of Word Representations in Vector Space](https://arxiv.org/abs/1301.3781), Mikolov et al., ICLR Workshop, 2013.
3. [Sequence to Sequence Learning with Neural Networks](https://arxiv.org/abs/1409.3215), Sutskever et al., NeurIPS, 2014.
4. [Neural Machine Translation by Jointly Learning to Align and Translate](https://arxiv.org/abs/1409.0473), Bahdanau et al., ICLR, 2015.
5. [Attention Is All You Need](https://arxiv.org/abs/1706.03762), Vaswani et al., NeurIPS, 2017.
6. [Training Language Models to Follow Instructions with Human Feedback](https://arxiv.org/abs/2203.02155), Ouyang et al., NeurIPS, 2022.
