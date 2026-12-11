---
title: Using the API
---

# Using the API

An **API** (application programming interface) lets your program send a request to a model and receive its response. This book uses OpenAI's [Responses API](https://developers.openai.com/api/docs/guides/text).

## Setup

1. Install the packages in your virtual environment:

   ```bash
   pip install openai python-dotenv
   ```

2. Create an API key on the [OpenAI platform](https://platform.openai.com/api-keys).
3. Create a file named **.env** in your project's root directory:

   ```bash
   OPENAI_API_KEY=your-key-here
   ```

:::danger
Your API key is a password that can spend money. Never put it in your code, and never commit **.env** to GitHub. Confirm that `.env` is listed in your **.gitignore**.
:::

## First Request

```python showLineNumbers title="src/llm_api_access.py"
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

response = client.responses.create(
    model='gpt-6-luna',
    input="Say 'Hello World'."
)

print(response.output_text)
print(response.usage)
```

* L4: Read the key from **.env** into the environment.
* L5: Create a client, which finds the key in the environment.
* L7-10: Send a request with the name of the model and the input text.
* L12: Print the text of the response.
* L13: Print the number of input and output tokens, which determines the cost.

## Instructions and Roles

You can tell the model how to behave separately from what you are asking:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    instructions='You are a calculator. Reply with a number only.',
    input='What is (2 + 3) * 4?'
)
```

The model keeps no memory between requests. To continue a conversation, send the earlier turns again, each marked with the **role** of its author:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    input=[
        {'role': 'developer', 'content': 'You are a calculator.'},
        {'role': 'user', 'content': 'What is (2 + 3) * 4?'},
        {'role': 'assistant', 'content': '20'},
        {'role': 'user', 'content': 'Can you show me the full derivation?'}
    ]
)
```

* `developer`: instructions from you, the builder of the application.
* `user`: what the person using the application says.
* `assistant`: what the model said earlier.

The API can also store the conversation for you through the `previous_response_id` parameter.

<Quiz topic="large_language_models" id="Q10">

**Q10**: If every turn is sent again with each request, how does the cost of a conversation grow as it gets longer?

</Quiz>

## Common Parameters

| Parameter | What it controls |
|---|---|
| `model` | Which model answers. |
| `instructions` | How the model should behave. |
| `input` | The text or conversation to respond to. |
| `reasoning={'effort': ...}` | How much the model reasons before answering. GPT-6 Luna accepts `none`, `low`, `medium` (default), `high`, `xhigh`, and `max`. |
| `max_output_tokens` | The most tokens the model may generate, including reasoning. |

If the limit set by `max_output_tokens` is reached, `response.status` is `incomplete` and the text may be cut off or empty. Always check the status.

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    input='Explain what a token is in two sentences.',
    reasoning={'effort': 'low'},
    max_output_tokens=500
)

if response.status == 'completed':
    print(response.output_text)
print(response.usage.output_tokens_details.reasoning_tokens)
```

### Temperature and Top-p

Many language models let you control how the next token is chosen:

* **Temperature** reshapes the probabilities. A low value favors the most likely tokens, giving more predictable text. A high value gives less likely tokens more of a chance.
* **Top-p** keeps only the most likely tokens whose probabilities add up to *p*, and chooses among them.

Several recent reasoning models do not accept these two parameters, so leave them out unless the documentation for your model lists them. You will implement the idea behind them yourself in [Decoding Strategies](/chapters/decoding_strategies/sampling).

## A Reusable Helper

The assignments use [**src/llm_client.py**](https://github.com/emory-courses/nlp-essentials/blob/main/src/llm_client.py), which does two things:

* It sets the model in one place, so that it is easy to change.
* It saves each response in a **cache** file. Repeating the same request returns the saved response, which costs nothing and gives the same result every time.

```python showLineNumbers
from src.llm_client import generate

print(generate('Name the capital of Georgia, the U.S. state.'))
```

## Where This Goes Next

* `response.usage` counts **tokens**, not words. [Tokenization](/chapters/text_processing/overview) explains the difference.
* Besides generating text, an API can return an **embedding**, a list of numbers that represents the meaning of a text:

  ```python showLineNumbers
  response = client.embeddings.create(model='text-embedding-3-small', input='Emory University')
  print(len(response.data[0].embedding))  # 1536
  ```

  [Vector Space Models](/chapters/vector_space_models/overview) and [Distributional Semantics](/chapters/distributional_semantics/overview) explain where such numbers come from.

## References

* [Text generation](https://developers.openai.com/api/docs/guides/text), OpenAI documentation.
* [Reasoning models](https://developers.openai.com/api/docs/guides/reasoning), OpenAI documentation.
* [Embeddings](https://developers.openai.com/api/docs/guides/embeddings), OpenAI documentation.
