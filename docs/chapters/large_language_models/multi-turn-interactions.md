---
title: Multi-turn Interactions
status: done
---

# Multi-turn Interactions

A **multi-turn interaction** is a conversation in which each request builds on the earlier turns. The model keeps no memory between requests, so the earlier turns must be included every time, either by your program or by the API.

## Roles

To continue a conversation, send the earlier turns again, each marked with the **role** of its author:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    reasoning={'effort': 'none'},
    input=[
        {'role': 'developer', 'content': 'You are a pirate.'},
        {'role': 'user', 'content': 'Say hello.'},
        {'role': 'assistant', 'content': 'Ahoy there!'},
        {'role': 'user', 'content': 'Now say goodbye.'},
        {'role': 'assistant', 'content': 'Fair winds and goodbye, matey!'},
        {'role': 'user', 'content': 'Now say thank you.'}
    ]
)
```

* L4: `input` is a list of messages instead of a single text. Each message is a dictionary with its `role` and `content`.
* L5: `developer` messages are written by the developer who builds the application. They are the conversation's equivalent of `instructions`, and take priority over `user` messages. The API also accepts `system`, which means the same.
* L6, L8, L10: `user` messages are written by the person using the application.
* L7, L9: `assistant` messages are written by the model in an earlier turn.

<Run>

```python
print('answer:', response.output_text)
print(' input:', response.usage.input_tokens, 'tokens')
```

```text
answer: Thank ye, matey!
 input: 59 tokens
```

</Run>

The model answers in the pirate voice that the first message set, and `input_tokens` counts every message that was sent.

## History

For each turn, the program adds the user's message to a list, called the **history**, sends the whole history, and adds the model's answer to it. The first message in the history is a long `developer` message that describes Captain Redbeard and his pirate ship [Salty Gull](https://github.com/emory-courses/nlp-essentials/blob/main/dat/pirate_captain.txt), so that the model can chat with you as the captain. The function `developer_message()` creates this message:

```python showLineNumbers
def developer_message(path: str = 'dat/pirate_captain.txt') -> dict:
    with open(path) as fin:
        return {'role': 'developer', 'content': fin.read()}
```

* L1: `path` is the path of the text file with the description. The function returns the message as a dictionary with its `role` and `content`.
* L2-3: The file is read as in [Prompt Caching](prompt-caching#prefix).

The function `reply()` performs one turn of the conversation:

```python showLineNumbers
from openai import OpenAI
from openai.types.responses import Response

def reply(client: OpenAI, history: list[dict], message: str) -> Response:
    history.append({'role': 'user', 'content': message})
    response = client.responses.create(
        model='gpt-6-luna',
        input=history,
        reasoning={'effort': 'none'},
        max_output_tokens=300
    )
    history.append({'role': 'assistant', 'content': response.output_text})
    return response
```

* L4: `client` is the one created in [LLM API](llm-api), `history` is the list of all messages so far, and `message` is the new message of the user. The function returns the whole response.
* L4-13: `history: list[dict]` annotates a [list](https://docs.python.org/3/tutorial/datastructures.html#more-on-lists) whose items are dictionaries, and `append()` adds an item at the end of the list. The function changes the caller's `history` in place, so the caller does not need to reassign it.

Let us chat with the captain:

<Run>

```python
history = [developer_message()]

while True:
    message = input('You: ')
    if not message: break
    response = reply(client, history, message)
    print(f'Bot: {response.output_text}')
```

```text
You: Who is your first mate?
Bot: Aye, me first mate is Mabel Cutlass. She can tie any knot in the dark, matey!
You: What does the cook put in the stew?
Bot: Arr, Old Barnaby puts fish, onions, and a secret spice in the stew. The crew reckons it’s cinnamon, but he won’t say!
You: Where is the ship going?
Bot: Aye, the Salty Gull is sailing from Port Royal to Skull Cove, where a chest of silver is said to lie beneath a crooked palm tree, matey!
You:
```

</Run>

The loop reads a question, prints the answer, and stops at an empty line. [`input()`](https://docs.python.org/3/library/functions.html#input) waits for the user to type a line and returns it as a string. An empty string counts as false, so `if not message:` is true when the user presses Enter without typing anything.

## Stored Responses

The API can also keep the conversation for you. Pass the `id` of an earlier response as `previous_response_id`, and the API puts the stored turns before the new message:

```python showLineNumbers
first = client.responses.create(model='gpt-6-luna', reasoning={'effort': 'none'}, input=[{'role': 'developer', 'content': 'You are a pirate.'}, {'role': 'user', 'content': 'Say hello.'}])
second = client.responses.create(model='gpt-6-luna', reasoning={'effort': 'none'}, input='Now say goodbye.', previous_response_id=first.id)
third = client.responses.create(model='gpt-6-luna', reasoning={'effort': 'none'}, input='Now say thank you.', previous_response_id=second.id)
```

* L1: The first request is stored by the API, and its response has an `id`.
* L2-3: Each later request sends only the new message and the `id` of the previous response, not the earlier turns. The API follows the chain of ids back to the first request, so the third request includes both earlier turns.

<Run>

```python
for response in (first, second, third):
    print(response.usage.input_tokens, 'input tokens:', response.output_text)
```

```text
18 input tokens: Ahoy there! 👋
38 input tokens: Fair winds and goodbye, matey! 🏴‍☠️
68 input tokens: Thank ye kindly, matey! 🏴‍☠️
```

</Run>

* The model keeps the pirate voice from the first turn, although the later requests did not contain it.
* The last `input_tokens` is comparable to the 59 of the request in [Roles](#roles), which sent all the turns itself, because the third request includes the turns stored before it. The difference comes from the wording of the model's own earlier replies.

Stored responses save code, not cost. They are billed like turns you send yourself, and with reasoning on they can cost more: the stored turns include the model's reasoning, which is billed as input, while a history that keeps only `output_text` does not.

## Developer vs. Instructions

Both give the model guidance, but they differ in what happens after the request:

| | Developer message | Instructions |
|---|---|---|
| Where | The first message in `input` | A parameter of the request |
| Stored chain | Stored with the turns, so every later turn includes it | Not stored, so each request must send it again |
| Changing it | Fixed once the chain starts | Can differ from request to request |
| Caching | Cached as part of the [prefix](prompt-caching) | On GPT-6 Luna, cached as part of the prefix as long as it stays the same; on GPT-6.2 and later models, never cached |

Use a `developer` message for guidance that applies to the whole conversation, and `instructions` for a single request or for guidance that changes between turns.

This chapter has counted tokens on almost every page, but not explained how a text is split into them. [Tokenization](/chapters/tokenization/overview) begins with the most natural pieces, words, and ends with the tokens of today's LLMs.

<Quiz hw="hw1" id="Q14">

**Q14** (0.3 pts): Every turn of a conversation includes the whole history again. How does the input cost of each turn, and of the whole conversation, grow as the conversation gets longer?

</Quiz>

## References

1. Source: [src/multi_turn_interactions.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/multi_turn_interactions.py).
2. [Conversation state](https://developers.openai.com/api/docs/guides/conversation-state), OpenAI documentation.
3. [More on lists](https://docs.python.org/3/tutorial/datastructures.html#more-on-lists), Python documentation.
4. [input()](https://docs.python.org/3/library/functions.html#input), Python documentation.
