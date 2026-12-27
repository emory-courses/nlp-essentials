---
title: Language Models in LLMs
status: done
---

# Language Models in LLMs

An LLM does the same job as the bigram model of this chapter: it assigns a probability to every token that could come next. The difference is where the probabilities come from. A bigram model looks them up in a table of counts, while an LLM calculates them from the whole text before the next token, with billions of learned numbers.

## Next-token Probabilities

The API can return the probabilities of the tokens that a model writes. The function `generate()` asks GPT-6 Luna for them, using the `client` from [LLM API](../large_language_models/llm-api#first-request):

```python showLineNumbers
from openai import OpenAI

def generate(client: OpenAI, instructions: str, text: str) -> list:
    response = client.responses.create(
        model='gpt-6-luna',
        reasoning={'effort': 'none'},
        instructions=instructions,
        input=text,
        max_output_tokens=50,
        include=['message.output_text.logprobs'],
        top_logprobs=5
    )
    return response.output[0].content[0].logprobs
```

* L3: `client` sends the request, `instructions` say what to do, and `text` is the text of the user. The function returns a list with one object for each token that the model wrote. Its `token` is the text of the token, and its `logprob` is the natural logarithm of its probability.
* L6: GPT-6 Luna returns probabilities only without reasoning. With reasoning, the request fails.
* L10-11: Ask for the log probabilities, and for up to 5 of the most probable tokens at each position, in [`top_logprobs`](https://developers.openai.com/api/reference/resources/responses/methods/create). The API returns them only for tokens that the model writes, not for the text that you send.

Let us compare the predictions of the bigram model after "_his_" with those of GPT-6 Luna, which gets more and more context:

<Run>

```python
import math
from src.ngram_models import BOOKS, bigram_estimation, read_paragraphs, top
from src.sequence_probability import add_init

bigrams = bigram_estimation(add_init(read_paragraphs(BOOKS[:6])))
print('bigram model, after "his":')
for word, prob in top(bigrams['his'], 3): print(f'{word:>5} {prob:.2f}')
for text in ['his', 'raised his', 'The Tin Woodman raised his', 'The Wizard raised his']:
    first = generate(client, 'Continue the text. Write only what comes next, without repeating the text.', text)[0]
    print(f'\nGPT-6 Luna, after "{text}":')
    for item in first.top_logprobs[:3]: print(f'{item.token.strip():>5} {math.exp(item.logprob):.2f}')
```

```text
bigram model, after "his":
 head 0.05
  own 0.02
 eyes 0.02

GPT-6 Luna, after "his":
   is 0.18
  His 0.16
 hand 0.11

GPT-6 Luna, after "raised his":
 hand 0.73
voice 0.17
   ey 0.07

GPT-6 Luna, after "The Tin Woodman raised his":
  axe 0.93
   sh 0.03
   ax 0.01

GPT-6 Luna, after "The Wizard raised his":
 wand 0.95
   ey 0.01
  The 0.01
```

</Run>

* `math.exp()` turns a log probability back into a probability.
* With only "_his_", GPT-6 Luna is uncertain too. Two words are enough to expect a part of the body or a voice.
* With the subject of the sentence, it expects an axe for the Tin Woodman and a wand for the Wizard, although the last two words are the same.
* Some items are only the beginning of a word, such as "_ey_", because the model predicts [tokens](../tokenization/tokenization-in-llms), not words.

<Quiz hw="hw3" id="Q12">

**Q12** (0.2 pts): Most long texts that you send to an LLM have never been written before, so no count exists for what comes after them. Why can an LLM still predict the next token well, although an n-gram model cannot?

</Quiz>

## Training Loss

The probabilities of a bigram model come from counting. Those of an LLM come from **training**: the model reads a huge amount of text, predicts each token from the ones before it, and is corrected a little whenever the real next token had a low probability. How wrong a prediction was is measured by the **loss**, the negative log probability of the token that really came next:

```python showLineNumbers
def loss(prob: float) -> float:
    return -math.log(prob)
```

* L1: `prob` is the probability that a model gave to the token that really came next. The function returns the loss, which is 0 for a probability of 1 and grows as the probability falls.

In the first Oz book, the Tin Woodman does raise his axe. This is the loss of both models for this word:

<Run>

```python
for name, prob in [('bigram', bigrams['his']['axe']), ('GPT-6 Luna', 0.93)]:
    print(f'{name:>10}: probability {prob:.3f}, loss {loss(prob):.2f}')
```

```text
    bigram: probability 0.016, loss 4.16
GPT-6 Luna: probability 0.930, loss 0.07
```

</Run>

The loss of the bigram model is much higher, although it was trained on this very sentence.

The loss is the self-information of [Entropy and Perplexity](entropy-and-perplexity), with the natural logarithm instead of base 2. The average loss over a text is therefore the cross-entropy, and $e^\text{loss}$ is the perplexity. When a report says that the loss of an LLM fell from 3 to 2 during training, its perplexity fell from about 20 to about 7. Counting has the same goal, because it is [maximum likelihood estimation](sequence-probability#markov-assumption): it finds the probabilities with the lowest loss that a table of pairs can have on the training text.

<Quiz hw="hw3" id="Q13">

**Q13** (0.2 pts): An LLM is first trained only to predict the next token. Nobody tells it any facts or rules of grammar. Why does it learn both anyway?

</Quiz>

## Confidence

The [chain rule](sequence-probability#chain-rule) also works for an LLM: multiplying the probabilities of all tokens of an answer gives the probability of the whole answer. This is often used as the **confidence** of the model, because it shows how sure the model is. The function `confidence()` calculates it:

```python showLineNumbers
def confidence(tokens: list) -> float:
    return math.exp(sum(token.logprob for token in tokens))
```

* L1: `tokens` is the result of `generate()`. The function returns the probability of the answer, between 0 and 1.
* L2: `token.logprob` is the log probability of one token, as in `generate()`. Adding the logarithms and then applying `math.exp()` gives the same result as multiplying the probabilities, as in [Sequence Probability](sequence-probability#log-probabilities).

Let us ask one question about Emory and four about the Oz books:

<Run>

```python
questions = [
    'Who was the first president of Emory College?',
    'How many chapters does The Wonderful Wizard of Oz have?',
    'How many chapters does The Marvelous Land of Oz have?',
    'How many chapters does Dorothy and the Wizard in Oz have?',
    'How many chapters does The Road to Oz have?'
]
print(f"{'confidence':>10}  {'answer':<15}  question")
for question in questions:
    tokens = generate(client, 'Answer with only the name or number.', question)
    answer = ''.join(token.token for token in tokens)
    print(f'{confidence(tokens):>10.2f}  {answer:<15}  {question}')
```

```text
confidence  answer           question
      0.37  Ignatius A. Few  Who was the first president of Emory College?
      1.00  24               How many chapters does The Wonderful Wizard of Oz have?
      0.85  30               How many chapters does The Marvelous Land of Oz have?
      0.92  21               How many chapters does Dorothy and the Wizard in Oz have?
      0.04  22               How many chapters does The Road to Oz have?
```

</Run>

* The first two answers are correct. The other three are wrong: the books have 24, 20 and 24 chapters.
* For the last question, the low confidence is a useful warning. For the two before it, the model is wrong and still very sure.

High confidence means that a model finds its answer likely, not that the answer is true. How well the two agree depends on the training. In the [report on GPT-4](https://arxiv.org/abs/2303.08774), the confidence of the model matched how often it was right after it had learned to predict the next token, but much less after it was trained to be a helpful assistant.

<Quiz hw="hw3" id="Q14">

**Q14** (0.2 pts): GPT-6 Luna gave the correct name of the first president of Emory College, but its confidence was only 0.37. How can a model that knows the answer have a low confidence?

</Quiz>

## Counts and Parameters

Every probability of a bigram model can be explained. $P(\textit{Dorothy}|\textit{said})$ is 0.131 because 249 of the 1,898 words after "_said_" are "_Dorothy_", and we can find each of these places in the books. The 0.93 of "_axe_" has no such explanation. It is calculated from billions of parameters, none of which stands for the Tin Woodman or his axe.

People therefore had good reasons to like n-gram models, but the models that nobody can read predict better. LLMs are large neural networks, and already in 2003, a [small one](https://www.jmlr.org/papers/v3/bengio03a.html) was compared with the best n-gram models. The perplexity of the n-gram model was 24% higher on a collection of about a million words, and 8% higher on a larger one.

Both kinds of model stop at the same point: they give a probability for every possible next token, but do not say which one to write. [Decoding Strategies](/chapters/decoding_strategies/overview) looks at how to choose.

## References

1. Source: [src/language_models_in_llms.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/language_models_in_llms.py).
2. [A Neural Probabilistic Language Model](https://www.jmlr.org/papers/v3/bengio03a.html), Bengio et al., Journal of Machine Learning Research, 3, 2003.
3. [GPT-4 Technical Report](https://arxiv.org/abs/2303.08774), OpenAI, 2023.
4. [Create a model response](https://developers.openai.com/api/reference/resources/responses/methods/create), OpenAI API reference.
