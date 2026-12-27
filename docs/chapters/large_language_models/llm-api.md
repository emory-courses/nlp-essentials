---
title: LLM API
status: done
---

# LLM API

An **API** (application programming interface) lets your program send a request to a model and receive its response. This book uses OpenAI's [Responses API](https://developers.openai.com/api/docs/guides/text).

## Setup

To send requests from Python, you need two packages and an API key:

1. Install the packages in your virtual environment:

   ```bash
   pip install openai python-dotenv
   ```

2. Create an API key on the [OpenAI platform](https://platform.openai.com/api-keys).
3. Create a file named .env in your project's root directory:

   ```bash
   OPENAI_API_KEY=your-key-here
   ```

:::danger
Your API key is a password that can spend money. Never put it in your code, and never commit .env to GitHub. Confirm that .env is listed in your .gitignore.
:::

## First Request

Let us send a short text to a model, and print its answer and how many tokens it used. Like the other examples in this chapter, this one uses GPT-6 Luna, which is among the cheapest models in the [price table](llm-comparisons#price-and-context-window) and good enough for these tasks.

```python showLineNumbers
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

response = client.responses.create(
    model='gpt-6-luna',
    input='Say hello.'
)
```

* L4: Read the key from .env into the environment.
* L5: Create a client, which finds the key in the environment.
* L7-10: Send a request with the name of the model and the input text.

<Run>

```python
print(response.output_text)
print(response.usage)
```

```json
Hello!
ResponseUsage(
    input_tokens=9,
    output_tokens=6,
    total_tokens=15,
    input_tokens_details=InputTokensDetails(cache_write_tokens=0, cached_tokens=0, cache_write_tokens_details=InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=0, ttl_30m_tokens=0)),
    output_tokens_details=OutputTokensDetails(reasoning_tokens=0))
```

</Run>

The first line is the model's answer, `Hello!`. The second line is `response.usage`. Notice that the one-word answer is counted as 6 output tokens, and the two-word input as 9 input tokens. The usage counts [tokens](/chapters/tokenization/overview), the units the model reads and writes:

| Field | What it counts |
|---|---|
| `input_tokens` | Tokens in your request. A GPT tokenizer splits the two-word input into 3 tokens (`Say`, ` hello`, `.`). The API also adds 6 fixed tokens, 4 to mark the message and 2 once per request, which makes 9. |
| `output_tokens` | Tokens the model generated, including any reasoning tokens. A GPT tokenizer splits the answer into 2 tokens (`Hello`, `!`). The count also includes about 4 fixed tokens added around the answer, which makes 6. |
| `total_tokens` | `input_tokens` + `output_tokens` (9 + 6 = 15). |
| `input_tokens_details` | A breakdown of the input tokens, mostly about [caching](prompt-caching). All the counts are 0 here because this short, first-time request has nothing to reuse. |
| `output_tokens_details` | A breakdown of the output tokens. `reasoning_tokens` counts those spent on [reasoning](reasoning) before the answer, which are billed as output but do not appear in `output_text`. It is 0 in this request. |

The cost of a request is its tokens times the price per token. GPT-6 Luna charges \$0.10 per million input tokens and \$0.50 per million output tokens (see [Price and Context Window](llm-comparisons#price-and-context-window)), so this request costs:

* Input: 9 × \$0.10 / 1,000,000 = \$0.0000009
* Output: 6 × \$0.50 / 1,000,000 = \$0.0000030
* Total: \$0.0000009 + \$0.0000030 = \$0.0000039, or about 256,000 such requests for one dollar.

:::tip
The examples in the rest of this chapter reuse this `client`.
:::

## Instructions

The `instructions` parameter is the **system prompt**, guidance from you as a developer on how the model should behave. It is kept separate from the `input`, which is what the user asks. It applies to this request only:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    instructions='You are a pirate.',
    input='Say hello.'
)
```

* L3-4: The guidance goes in `instructions`, and the `input` is the same as before.

<Run>

```python
print('answer:', response.output_text)
print(' input:', response.usage.input_tokens, 'tokens')
print('output:', response.usage.output_tokens, 'tokens')
```

```text
answer: Ahoy there! 👋
 input: 18 tokens
output: 10 tokens
```

</Run>

The model answers in character, as the instructions asked. The input is 18 tokens, twice as many as the previous request, because the instructions are sent as a message of their own: `You are a pirate.` takes 5 tokens, `Say hello.` takes 3, each of the two messages adds 4 fixed tokens, and the request adds 2. The output is 10 tokens because the answer, `Ahoy there! 👋`, takes 6 tokens (2 of them for the emoji) and the fixed tokens add about 4 more.

Both answers are plain text, which is easy to read for people but not for a program. [Structured Output](structured-output) turns the answer into data.

<Quiz hw="hw1" id="Q9">

**Q9** (0.2 pts): Sending "You are a pirate. Say hello." as the `input` would likely get a greeting similar to the one above. Why should an application still put "You are a pirate." in the `instructions`?

</Quiz>

## References

1. Source: [src/llm_api.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/llm_api.py).
2. [Text generation](https://developers.openai.com/api/docs/guides/text), OpenAI documentation.
