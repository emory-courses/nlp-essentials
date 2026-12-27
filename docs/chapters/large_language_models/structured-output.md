---
title: Structured Output
status: done
---

# Structured Output

A model's answer is free text, which is hard for a program to use. With **structured output**, the answer is data that a program can read, and you can describe the form that it must follow. There are three ways: the first two return the answer as JSON text, and the third turns the JSON into a Python object.

## JSON Mode

The simplest way is to ask for JSON in your input and set the format to `json_object`, which makes the answer valid JSON. The word "JSON" must appear in the `input`; if it is only in the `instructions`, the API returns an error. Read the answer with `json.loads()`:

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

## JSON Schema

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

## Pydantic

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

In all three ways, the form of the answer is guaranteed only when the model completes it. If the response is cut off by a [token limit](reasoning#token-limit), the JSON can be broken or missing, and if the model refuses the request, the answer is a refusal instead of your data. A program should handle both cases.

The right form does not mean that the values are right, however. [Reasoning](reasoning) lets the model think before it answers.

<Quiz hw="hw1" id="Q10">

**Q10** (0.2 pts): Pydantic writes the schema for you. When would you still use JSON mode, or write a JSON schema yourself? Give a situation for each.

</Quiz>

## References

1. Source: [src/structured_output.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/structured_output.py).
2. [Structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs), OpenAI documentation.
3. [Inheritance](https://docs.python.org/3/tutorial/classes.html#inheritance), Python documentation.
4. [typing: Support for type hints](https://docs.python.org/3/library/typing.html), Python documentation.
5. [Models](https://docs.pydantic.dev/latest/concepts/models/), Pydantic documentation.
