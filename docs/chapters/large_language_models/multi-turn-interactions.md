---
title: Multi-turn Interactions
---

# Multi-turn Interactions

The model keeps no memory between requests. To hold a conversation, you keep the list of messages so far and send all of it with every request. This page shows how to mark each message with a role, how to build a simple conversation, and why a long conversation costs more. The examples use the `client` created in [LLM API](llm-api).

## Roles

To continue a conversation, send the earlier turns again, each marked with the **role** of its author:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    input=[
        {'role': 'developer', 'content': 'You are a pirate.'},
        {'role': 'user', 'content': 'Say hello.'},
        {'role': 'assistant', 'content': 'Ahoy!'},
        {'role': 'user', 'content': 'Now say goodbye.'}
    ]
)

print(response.output_text)
print(response.usage)
```

```json title="Output"
Fair winds and goodbye, matey!
ResponseUsage(
    input_tokens=35,
    output_tokens=12,
    total_tokens=47,
    input_tokens_details=InputTokensDetails(cache_write_tokens=0, cached_tokens=0, cache_write_tokens_details=InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=0, ttl_30m_tokens=0)),
    output_tokens_details=OutputTokensDetails(reasoning_tokens=0))
```

* `developer`: written by you, the developer who builds the application. It gives the same kind of guidance as `instructions`, but as a message in the conversation, and it takes priority over `user` messages. The API also accepts `system` for the same purpose.
* `user`: written by the person using the application.
* `assistant`: written by the model in an earlier turn.

Use `instructions` when you send a single request. When you send a conversation, put the guidance in the first `developer` message so that it is sent again with every turn. The API can also store the conversation for you through the `previous_response_id` parameter, but it does not carry `instructions` over to the next request, while a `developer` message stays in the conversation.

## A Simple Conversation

A conversation is a list of messages, which we call the **history**. For each turn, the program adds the user's message to the history, sends the whole history, and adds the model's answer to it. The first message in the history is a long `developer` message that holds the beginning of [The Chronicles of Narnia](https://github.com/emory-courses/nlp-essentials/blob/main/dat/chronicles_of_narnia.txt), so that the model can answer questions about it:

```python showLineNumbers title="src/multi_turn_interactions.py"
def developer_message(path: str = 'dat/chronicles_of_narnia.txt', length: int = 6000) -> dict:
    with open(path) as fin:
        story = fin.read()[:length].rsplit('\n', 1)[0]

    content = 'You are a reading assistant. Answer questions using only the story below, in one sentence.\n\n' + story
    return {'role': 'developer', 'content': content}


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


history = [developer_message()]

while True:
    message = input('You: ')
    if not message:
        break
    response = reply(client, history, message)
    print(f'Bot: {response.output_text}')
    print(response.usage)
```

* `developer_message()`: Build the first message, which tells the model what to do and gives it the first 6,000 characters of the story.
* `reply()`: Add the user's message to the history, send the history, and add the answer to the history as an `assistant` message.
* The loop reads a question, prints the answer and its usage, and stops at an empty line.

```json title="Output"
You: Who are the four children?
Bot: The four children are Peter, Susan, Edmund, and Lucy.
ResponseUsage(
    input_tokens=1406,
    output_tokens=17,
    total_tokens=1423,
    input_tokens_details=InputTokensDetails(cache_write_tokens=1403, cached_tokens=0, cache_write_tokens_details=InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=0, ttl_30m_tokens=1403)),
    output_tokens_details=OutputTokensDetails(reasoning_tokens=0))
You: Where were they sent?
Bot: They were sent to the house of an old Professor in the country.
ResponseUsage(
    input_tokens=1434,
    output_tokens=18,
    total_tokens=1452,
    input_tokens_details=InputTokensDetails(cache_write_tokens=28, cached_tokens=1403, cache_write_tokens_details=InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=0, ttl_30m_tokens=28)),
    output_tokens_details=OutputTokensDetails(reasoning_tokens=0))
You: Who is Lucy?
Bot: Lucy is the youngest of the four children, the sister of Peter, Susan, and Edmund.
ResponseUsage(
    input_tokens=1462,
    output_tokens=23,
    total_tokens=1485,
    input_tokens_details=InputTokensDetails(cache_write_tokens=28, cached_tokens=1431, cache_write_tokens_details=InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=0, ttl_30m_tokens=28)),
    output_tokens_details=OutputTokensDetails(reasoning_tokens=0))
You:
```

The `input_tokens` of the three turns are 1,406, 1,434 and 1,462.

<Quiz topic="large_language_models" id="Q12">

**Q12**: If every turn is sent again with each request, how does the cost of a conversation grow as it gets longer?

</Quiz>

## Caching

The long `developer` message is the same in every turn. Sending it again and paying for it each time would be wasteful, so the API does **prompt caching**: it remembers the start of a request, called a **prefix**, and reuses it when a later request begins with exactly the same prefix. Caching is automatic, and it only applies to prefixes of at least 1,024 tokens, which is why the short requests on the other pages always show 0 cached tokens.

The usage above shows the caching in action:

* **Turn 1:** `cache_write_tokens` is 1,403 and `cached_tokens` is 0. Nothing was in the cache yet, so the API saved the prefix. All of it was saved for 30 minutes (`ttl_30m_tokens`), the default lifetime.
* **Turn 2:** `cached_tokens` is 1,403. The first 1,403 tokens were read from the cache, and `cache_write_tokens` is 28 for the new question and answer that were saved after them.
* **Turn 3:** `cached_tokens` grows to 1,431, because the prefix now includes the second question and answer.

Cached tokens are cheaper, and saved tokens are more expensive. GPT-6 Luna charges $0.10$ per million tokens for ordinary input, $0.01$ per million for cached input, and $0.125$ per million for tokens written to the cache for 30 minutes. A longer lifetime of 12 hours is also available, at a higher price for writing. The input of each turn splits into three kinds of tokens:

| Turn | `input_tokens` | `cached_tokens` | `cache_write_tokens` | Other input tokens | Input cost with caching (USD) | Input cost without caching (USD) |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1,406 | 0 | 1,403 | 3 | 0.0001757 | 0.0001406 |
| 2 | 1,434 | 1,403 | 28 | 3 | 0.0000178 | 0.0001434 |
| 3 | 1,462 | 1,431 | 28 | 3 | 0.0000181 | 0.0001462 |
| Total | | | | | 0.0002116 | 0.0004302 |

The first turn costs more with caching, because writing to the cache costs 25% more than ordinary input. From the second turn on, almost all of the history is read from the cache, and after three turns the input cost is about half. The output cost is the same either way.

To make the most of caching:

* Put the stable content first, such as the `developer` message and any reference text, and the part that changes last. OpenAI recommends putting reusable guidance in the first `developer` message, where it can be cached.
* Append new messages to the history. Changing or removing an earlier message changes the prefix, so the cache cannot be used from that point on.
* Expect different numbers when you run the example yourself. If you run it again within 30 minutes, even the first turn reads the prefix from the cache.

## References

1. Source: [src/multi_turn_interactions.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/multi_turn_interactions.py).
2. [Conversation state](https://developers.openai.com/api/docs/guides/conversation-state), OpenAI documentation.
3. [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching), OpenAI documentation.
