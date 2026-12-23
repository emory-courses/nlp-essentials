---
title: LLM API
status: done
---

# LLM API

An **API** (application programming interface) lets your program send a request to a model and receive its response. This book uses OpenAI's [Responses API](https://developers.openai.com/api/docs/guides/text).

## Setup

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

The following code sends a short text to the model and prints its answer and how many tokens it used.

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

* Print the text of the response.
* Print the number of input and output tokens, which determines the cost.

:::tip
The examples in the rest of this chapter reuse this `client`.
:::

The first line is the model's answer, `Hello!`. The second line is `response.usage`. Notice that the one-word answer is counted as 6 output tokens, and the two-word prompt as 9 input tokens. The usage counts [tokens](/chapters/text_processing/overview), the units the model reads and writes:

| Field | What it counts |
|---|---|
| `input_tokens` | Tokens in your request. A GPT tokenizer splits the 2-word prompt into 3 tokens (`Say`, ` hello`, `.`). The count also includes about 6 fixed tokens added around your text, which makes 9. |
| `output_tokens` | Tokens the model generated, including any reasoning tokens. A GPT tokenizer splits the answer into 2 tokens (`Hello`, `!`). The count also includes about 4 fixed tokens added around the answer, which makes 6. |
| `total_tokens` | `input_tokens` + `output_tokens` (9 + 6 = 15). |
| `input_tokens_details` | A breakdown of the input tokens, mostly about [caching](prompt-caching). All the counts are 0 here because this short, first-time request has nothing to reuse. |
| `output_tokens_details` | A breakdown of the output tokens. `reasoning_tokens` counts those spent on [reasoning](reasoning) before the answer, which are billed as output but do not appear in `output_text`. It is 0 in this request. |

The cost of a request is its tokens times the price per token. GPT-6 Luna charges \$0.10 per million input tokens and \$0.50 per million output tokens (see [Price and Context Window](llm-comparisons#price-and-context-window)), so this request costs:

* Input: 9 x \$0.10 / 1,000,000 = \$0.0000009
* Output: 6 x \$0.50 / 1,000,000 = \$0.0000030
* Total: \$0.0000009 + \$0.0000030 = \$0.0000039, or about 256,000 such requests for one dollar.

## Instructions

The `instructions` parameter is the **system prompt**, guidance from you as a developer on how the model should behave. It is kept separate from the `input`, which is what the user asks. It applies to this request only:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    instructions='You are a pirate.',
    input='Say hello.'
)
```

<Run>

```python
print(response.output_text)
print(response.usage)
```

```json
Ahoy there! 👋
ResponseUsage(
    input_tokens=18,
    output_tokens=10,
    total_tokens=28,
    input_tokens_details=InputTokensDetails(cache_write_tokens=0, cached_tokens=0, cache_write_tokens_details=InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=0, ttl_30m_tokens=0)),
    output_tokens_details=OutputTokensDetails(reasoning_tokens=0))
```

</Run>

The model answers in character, as the instructions asked. The input is 18 tokens, twice as many as the previous request, because the instructions are sent as a message of their own: `You are a pirate.` takes 5 tokens, `Say hello.` takes 3, and each of the two messages adds about 5 fixed tokens. The output is 10 tokens because the answer, `Ahoy there! 👋`, takes 6 tokens and the fixed tokens add about 4 more.

:::info
An emoji can take more than one token. The tokenizer has no single token for 👋, so it splits the character into 2 tokens, which is why a two-word answer with an emoji takes 6 tokens.
:::

<Quiz topic="large_language_models" id="Q9">

**Q9**: What is the difference between sending "You are a pirate. Say hello." as the `input` vs. "You are a pirate." as the `instructions` and "Say hello." as the `input` (as in the example above)?

</Quiz>

## Structured Output

A model's answer is free text, which is hard for a program to use. With **structured output**, the answer is data that a program can read, and you can describe the form that it must follow. There are three ways: the first two return the answer as JSON text, and the third turns the JSON into a Python object.

### JSON Mode

The simplest way is to ask for JSON in your input and set the format to `json_object`, which makes the answer valid JSON. Read it with `json.loads()`:

```python showLineNumbers
import json

response = client.responses.create(
    model='gpt-6-luna',
    input='Return the name, year and city as JSON. Emory University was founded in 1836 and is located in Atlanta.',
    text={'format': {'type': 'json_object'}}
)

founding = json.loads(response.output_text)
```

* L3-7: Send the request. The form of the answer is described only in words.
* L9: Convert the JSON text of the answer into a Python dictionary.

<Run>

```python
print(founding)
```

```json
{'name': 'Emory University', 'year': 1836, 'city': 'Atlanta'}
```

</Run>

JSON mode guarantees that the answer is valid JSON, but not that it has the fields you asked for.

:::tip
The word "JSON" must appear in the `input`. If you put it only in `instructions`, the API still returns an error.
:::

### JSON Schema

A **JSON schema** describes the fields of a JSON object and the type of each field. Pass it in the `text` parameter, and the answer is guaranteed to match it:

```python showLineNumbers
import json

schema = {
    'type': 'object',
    'properties': {
        'name': {'type': 'string'},
        'year': {'type': 'integer'},
        'city': {'type': 'string'}
    },
    'required': ['name', 'year', 'city'],
    'additionalProperties': False
}

response = client.responses.create(
    model='gpt-6-luna',
    input='Emory University was founded in 1836 and is located in Atlanta.',
    text={'format': {'type': 'json_schema', 'name': 'founding', 'schema': schema, 'strict': True}}
)

founding = json.loads(response.output_text)
```

* L3-12: Define the form of the answer, with the name and the type of each field. With `strict`, every field must be listed in `required` and `additionalProperties` must be `False`, or the API returns an error.
* L14-18: Send the request with the schema in the `format`. `strict` makes the model follow the schema exactly.
* L20: Convert the JSON text of the answer into a Python dictionary.

<Run>

```python
print(founding)
print(founding['year'])
```

```json
{'name': 'Emory University', 'year': 1836, 'city': 'Atlanta'}
1836
```

</Run>

### Pydantic

[Pydantic](https://docs.pydantic.dev/), which is installed together with `openai`, writes the schema for you from a Python class. Pass the class to `responses.parse()` instead of `responses.create()`, and the answer comes back as an object of the class:

```python showLineNumbers
from pydantic import BaseModel

class Founding(BaseModel):
    name: str
    year: int
    city: str

response = client.responses.parse(
    model='gpt-6-luna',
    input='Emory University was founded in 1836 and is located in Atlanta.',
    text_format=Founding
)
```

* L3: Define the form of the answer as a class. `Founding(BaseModel)` means `Founding` _inherits_ from `BaseModel` ([inheritance](https://docs.python.org/3/tutorial/classes.html#inheritance)), so it gets everything Pydantic provides without you writing it, such as building the schema, checking values, and `model_dump()`.
* L4-6: Define the fields with _type annotations_ ([typing](https://docs.python.org/3/library/typing.html)). `name: str` says the field `name` holds a string. Python itself does not enforce annotations, but Pydantic reads them to build the JSON schema, and to check and convert the values it receives (e.g., `year` must be an integer).
* L8-12: Send the request with the class as the `text_format`.

<Run>

```python
print(response.output_parsed)
print(response.output_parsed.year)
print(response.output_parsed.model_dump())
```

```json
name='Emory University' year=1836 city='Atlanta'
1836
{'name': 'Emory University', 'year': 1836, 'city': 'Atlanta'}
```

</Run>

* `output_parsed` is an object of the class.
* Its fields are attributes with the types you defined, so `year` is the integer `1836`.
* `model_dump()` converts the object into a dictionary, like the one from the JSON schema.

<Quiz topic="large_language_models" id="Q10">

**Q10**: When would you use each of JSON mode, a JSON schema, and Pydantic to get structured output? Give a situation for each.

</Quiz>

<!-- :::tip
Check that `response.status` is `completed` before you read a structured answer. If the request is cut off by `max_output_tokens`, the JSON can be broken or empty, and `output_parsed` is `None`.
::: -->

## References

1. Source: [src/llm_api.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/llm_api.py).
2. [Text generation](https://developers.openai.com/api/docs/guides/text), OpenAI documentation.
3. [Structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs), OpenAI documentation.
4. [Inheritance](https://docs.python.org/3/tutorial/classes.html#inheritance), Python documentation.
5. [typing: Support for type hints](https://docs.python.org/3/library/typing.html), Python documentation.
6. [Models](https://docs.pydantic.dev/latest/concepts/models/), Pydantic documentation.
