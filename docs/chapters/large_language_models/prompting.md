---
title: Prompting
---

# Prompting

A **prompt** is the input given to a model, including any instructions. **Prompting** is writing that input so that the model does what you intend.

## Writing a Clear Prompt

Compare two prompts for the same task:

```text
Is this review good? "A warm, funny, engaging film."
```

```text
Classify the sentiment of the movie review below as one of:
very negative, negative, neutral, positive, very positive.
Reply with the label only.

Review: A warm, funny, engaging film.
```

The second prompt states the task, lists the allowed answers, specifies the form of the reply, and separates the instruction from the data.

## Zero-shot and Few-shot Prompting

* A **zero-shot** prompt describes the task without examples.
* A **few-shot** prompt includes a few solved examples before the new input.

```text
Classify the sentiment of each movie review.

Review: Dull, lifeless, and amateurishly assembled.
Label: very negative

Review: A warm, funny, engaging film.
Label: very positive

Review: Entertains by providing good, lively company.
Label:
```

<Quiz topic="large_language_models" id="Q10">

**Q10**: What can examples tell a model that a description of the task cannot? How could a poor choice of examples hurt?

</Quiz>

## Structured Output

A program cannot reliably read a free-form reply such as "I'd say it's fairly positive!". With **structured output**, you describe the form of the answer, and the API constrains the model to follow it.

```python showLineNumbers
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

class Sentiment(BaseModel):
    label: Literal['very negative', 'negative', 'neutral', 'positive', 'very positive']

load_dotenv()
client = OpenAI()

response = client.responses.parse(
    model='gpt-6-luna',
    instructions='Classify the sentiment of the movie review.',
    input='A warm, funny, engaging film.',
    text_format=Sentiment
)

if response.output_parsed:
    print(response.output_parsed.label)
```

* L7-8: Define the form of the answer with [Pydantic](https://docs.pydantic.dev/), where `Literal` lists the allowed values.
* L13: Use `parse()` instead of `create()`.
* L17: Pass the class as `text_format`.
* L20-21: `output_parsed` is an object of that class. It is empty if the model refused or did not finish.

The form of an answer is guaranteed for a completed response; its correctness is not.

## Where This Goes Next

* A prompt is the **context** from which the model predicts. [Sequence Modeling](/chapters/contextual_encoding/overview) explains how a model uses every part of it.
* [Vector Space Models](/chapters/vector_space_models/overview) solve the same classification task without an LLM.

## References

* [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165), Brown et al., NeurIPS 2020.
* [Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](https://arxiv.org/abs/2201.11903), Wei et al., NeurIPS 2022.
* [Structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs), OpenAI documentation.
