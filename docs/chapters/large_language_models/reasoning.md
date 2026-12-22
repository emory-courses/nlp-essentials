---
title: Reasoning
status: done
---

# Reasoning

A **reasoning model** thinks before it answers. This thinking is made of **reasoning tokens**, which are counted as output but do not appear in the response. The requests in [LLM API](llm-api) were simple, so their `reasoning_tokens` counts were 0. This page shows how to control reasoning and what it costs.

:::tip
The examples in this section use the `client` created in [LLM API](llm-api).
:::

## Effort

The **effort** controls how much the model reasons. GPT accepts `none`, `low`, `medium`, `high`, `xhigh`, and `max`; the higher the effort, the more the model reasons before answering. If you do not set it, the default is `medium`. The examples on this page use a calculation that needs reasoning:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    instructions='You are a calculator. Reply with a number only.',
    input='What is (17 * 24 - 9) / 13?'
)

print(response.output_text)
print(response.usage)
```

```json title="Output"
399/13
ResponseUsage(
    input_tokens=36,
    output_tokens=94,
    total_tokens=130,
    input_tokens_details=InputTokensDetails(cache_write_tokens=0, cached_tokens=0, cache_write_tokens_details=InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=0, ttl_30m_tokens=0)),
    output_tokens_details=OutputTokensDetails(reasoning_tokens=85))
```

Of the 94 output tokens, 85 are reasoning tokens, which are billed as output although they are not in the response. The answer is correct: $399 / 13 \approx 30.69$. To turn reasoning off, set the effort to `none`:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    instructions='You are a calculator. Reply with a number only.',
    input='What is (17 * 24 - 9) / 13?',
    reasoning={'effort': 'none'}
)

print(response.output_text)
print(response.usage)
```

```json title="Output"
435/13
ResponseUsage(
    input_tokens=36,
    output_tokens=7,
    total_tokens=43,
    input_tokens_details=InputTokensDetails(cache_write_tokens=0, cached_tokens=0, cache_write_tokens_details=InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=0, ttl_30m_tokens=0)),
    output_tokens_details=OutputTokensDetails(reasoning_tokens=0))
```

There are no reasoning tokens, so the request is cheap, but this time the answer is wrong: $(17 \times 24 - 9) / 13 = 399 / 13 \approx 30.69$, not $435 / 13$. Reasoning helps with harder problems.

<!-- :::info
GPT-6 Luna rejects `temperature` and `top_p` unless the effort is `none`. [Sampling](/chapters/decoding_strategies/sampling) explains what they do.
::: -->

## Token Limit

The `max_output_tokens` parameter sets the most tokens the model may generate, including reasoning tokens. If the limit is reached, `response.status` is `incomplete` and the text may be cut off or empty. With a high effort and a very small limit, the model can run out of tokens while it is still reasoning:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    instructions='You are a calculator. Reply with a number only.',
    input='What is (17 * 24 - 9) / 13?',
    reasoning={'effort': 'high'},
    max_output_tokens=16
)

print(response.status)
print(response.incomplete_details)
print(repr(response.output_text))
print(response.usage)
```

```json title="Output"
incomplete
IncompleteDetails(reason='max_output_tokens')
''
ResponseUsage(
    input_tokens=36,
    output_tokens=16,
    total_tokens=52,
    input_tokens_details=InputTokensDetails(cache_write_tokens=0, cached_tokens=0, cache_write_tokens_details=InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=0, ttl_30m_tokens=0)),
    output_tokens_details=OutputTokensDetails(reasoning_tokens=16))
```

The request is `incomplete` because of `max_output_tokens`, and `output_text` is empty: the limit was used up by reasoning before the model wrote the answer. Always check the status, and leave room for reasoning when you set the limit.

:::tip
An incomplete response still uses tokens, and you pay for them, even though it gives no answer. Here, `usage` counts all 16 output tokens as reasoning. Check the usage page on the [OpenAI platform](https://platform.openai.com/usage) to see what you were charged.
:::

## Summary

To see what the model reasoned about, ask for a **summary** of its reasoning. The next example has no limit, so that the model has room to reason, and uses a low effort. The summary comes back as an item of type `reasoning` in `response.output`:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    instructions='You are a calculator. Reply with a number only.',
    input='What is (17 * 24 - 9) / 13?',
    reasoning={'effort': 'low', 'summary': 'auto'}
)

summary = [part.text
           for item in response.output if item.type == 'reasoning'
           for part in item.summary]

print('\n'.join(summary))
print(response.output_text)
print(response.usage)
```

* L5: Ask for a summary of the reasoning, in addition to setting the effort.
* L8-10: `response.output` is a list of items, such as the reasoning and the message with the answer. Use a [list comprehension](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions) to keep the text of every part of the summary from the items of type `reasoning`.

```json title="Output"
**Calculating numbers**

I'm working through some math here. First, I compute 408 minus 9, which equals 399. Then, I divide that by 13, and it gives me approximately 30.6923076923, which seems to repeat. I notice that when I multiply 13 by 30, I get 390, with a remainder of 9. So, it looks like I’m confirming that the repeating decimal is indeed linked to the calculations I’m performing.
30.6923076923
ResponseUsage(
    input_tokens=36,
    output_tokens=53,
    total_tokens=89,
    input_tokens_details=InputTokensDetails(cache_write_tokens=0, cached_tokens=0, cache_write_tokens_details=InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=0, ttl_30m_tokens=0)),
    output_tokens_details=OutputTokensDetails(reasoning_tokens=41))
```

The summary is a short description of the reasoning, written by the model. The full reasoning is not available. The `summary` value can be `'auto'`, `'concise'`, or `'detailed'`; without it, no summary is returned. A summary is not guaranteed: for a very simple request like the earlier calculation, the summary may come back empty.

To compare, change `'low'` to `'high'` and run the same code:

```json title="Output"
**Calculating decimal values**

I need to calculate 17 times 24, which equals 408. Then, I subtract 9, which gives me 399. Dividing that by 13 results in approximately 30.6923076923, which is a repeating decimal. When I multiply 13 by 30, I get 390 and have a remainder of 9. So I can express this as 30 plus 9 over 13, which aligns with my previous decimal finding. I might clarify that the result is purely numerical.
30.6923076923
ResponseUsage(
    input_tokens=36,
    output_tokens=90,
    total_tokens=126,
    input_tokens_details=InputTokensDetails(cache_write_tokens=0, cached_tokens=0, cache_write_tokens_details=InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=0, ttl_30m_tokens=0)),
    output_tokens_details=OutputTokensDetails(reasoning_tokens=78))
```

The answer is the same, but the model used 78 reasoning tokens instead of 41.

## Choosing an Effort Level

A higher effort makes the model write more reasoning tokens, which are billed as output. To see whether this is worth it, we sent the same request 10 times at each effort level. An answer counts as correct if it equals 399 / 13, or about 30.69, even when written as a fraction.

| Effort | Correct answers (of 10) | Average reasoning tokens | Average output tokens | Average cost per request (USD) |
|---|---:|---:|---:|---:|
| `none` | 4 | 0 | 9.4 | 0.0000083 |
| `low` | 10 | 50.5 | 62.6 | 0.0000349 |
| `medium` | 10 | 81.6 | 92.1 | 0.0000497 |
| `high` | 10 | 86.8 | 97.8 | 0.0000525 |

Without reasoning, the model is the cheapest, but it was wrong in 6 of 10 requests, and nothing in the response tells you which ones. From `low` up, every answer was correct, yet `medium` cost about 40% more than `low`, and `high` about 50% more. For this problem, `low` is the best choice: it is the cheapest level that was always correct. Harder problems may need more effort, so test your own task before choosing.

<Quiz topic="large_language_models" id="Q11">

**Q11**: A reasoning model can give different answers to the same request, which makes it hard to use in production or in research that must be replicated. Name three ways to make its output more stable.

</Quiz>

## References

1. Source: [src/reasoning.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/reasoning.py).
2. [Reasoning models](https://developers.openai.com/api/docs/guides/reasoning), OpenAI documentation.
3. [List comprehensions](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions), Python documentation.
