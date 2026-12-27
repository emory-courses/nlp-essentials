---
title: Reasoning
status: done
---

# Reasoning

A **reasoning model** thinks before it answers. This thinking is made of **reasoning tokens**, which are counted as output but do not appear in the response. The requests in [LLM API](llm-api) were simple, so their `reasoning_tokens` counts were 0.

## Effort

The **effort** controls how much the model reasons. GPT-6 Luna accepts `none`, `low`, `medium`, `high`, `xhigh`, and `max`; the higher the effort, the more the model reasons before answering. Some models, such as GPT-6.2 Sol, do not accept `none`, so their reasoning cannot be turned off. If you do not set it, the default is `medium`. Let us use a calculation that needs reasoning, and leave the effort at its default:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    instructions='You are a calculator. Reply with a number only.',
    input='What is (17 * 24 - 9) / 13?'
)
```

* L3: Ask for the number only, so that the answer itself takes few tokens.

<Run>

```python
print('   answer:', response.output_text)
print('   output:', response.usage.output_tokens, 'tokens')
print('reasoning:', response.usage.output_tokens_details.reasoning_tokens, 'tokens')
```

```text
   answer: 399/13
   output: 94 tokens
reasoning: 85 tokens
```

</Run>

Of the 94 output tokens, 85 are reasoning tokens, which are billed as output although they are not in the response. The answer is correct: $399 / 13 \approx 30.69$. To turn reasoning off, set the effort to `none`:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    instructions='You are a calculator. Reply with a number only.',
    input='What is (17 * 24 - 9) / 13?',
    reasoning={'effort': 'none'}
)
```

* L5: `reasoning` is a dictionary, in which `effort` sets how much the model reasons.

<Run>

```python
print('   answer:', response.output_text)
print('   output:', response.usage.output_tokens, 'tokens')
print('reasoning:', response.usage.output_tokens_details.reasoning_tokens, 'tokens')
```

```text
   answer: 435/13
   output: 7 tokens
reasoning: 0 tokens
```

</Run>

There are no reasoning tokens, so the request is cheap, but this time the answer is wrong: $435 / 13$ instead of $399 / 13$. Reasoning helps with harder problems.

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
```

* L5-6: Ask for a high effort, but allow only 16 output tokens, the smallest limit that the API accepts.

<Run>

```python
print('   status:', response.status)
print('   reason:', response.incomplete_details.reason)
print('   answer:', repr(response.output_text))
print('   output:', response.usage.output_tokens, 'tokens')
print('reasoning:', response.usage.output_tokens_details.reasoning_tokens, 'tokens')
```

```text
   status: incomplete
   reason: max_output_tokens
   answer: ''
   output: 16 tokens
reasoning: 16 tokens
```

</Run>

The request is `incomplete` because of `max_output_tokens`, and `output_text` is empty: the limit was used up by reasoning before the model wrote the answer. Always check the status, and leave room for reasoning when you set the limit.

An incomplete response is not free: you pay for the 16 reasoning tokens even though you get no answer. The usage page on the [OpenAI platform](https://platform.openai.com/usage) shows what you were charged.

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
```

* L5: Ask for a summary of the reasoning, in addition to setting the effort.
* L8-10: `response.output` is a list of items, such as the reasoning and the message with the answer. Use a [list comprehension](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions) to keep the text of every part of the summary from the items of type `reasoning`.

<Run>

```python
print('\n'.join(summary))
print()
print('   answer:', response.output_text)
print('   output:', response.usage.output_tokens, 'tokens')
print('reasoning:', response.usage.output_tokens_details.reasoning_tokens, 'tokens')
```

```text
**Calculating numbers**

I'm working through some math here. First, I compute 408 minus 9, which equals 399. Then, I divide that by 13, and it gives me approximately 30.6923076923, which seems to repeat. I notice that when I multiply 13 by 30, I get 390, with a remainder of 9. So, it looks like I’m confirming that the repeating decimal is indeed linked to the calculations I’m performing.

   answer: 30.6923076923
   output: 53 tokens
reasoning: 41 tokens
```

</Run>

The summary is a short description of the reasoning, written by the model. The full reasoning is not available. The `summary` value can be `'auto'`, `'concise'`, or `'detailed'`; without it, no summary is returned. A summary is not guaranteed: it may come back empty, for example when the model reasons very little.

To compare, change `'low'` to `'high'` and run the same code:

<Run>

```text
**Calculating decimal values**

I need to calculate 17 times 24, which equals 408. Then, I subtract 9, which gives me 399. Dividing that by 13 results in approximately 30.6923076923, which is a repeating decimal. When I multiply 13 by 30, I get 390 and have a remainder of 9. So I can express this as 30 plus 9 over 13, which aligns with my previous decimal finding. I might clarify that the result is purely numerical.

   answer: 30.6923076923
   output: 90 tokens
reasoning: 78 tokens
```

</Run>

The answer is the same, but the model used 78 reasoning tokens instead of 41.

## Effort and Cost

A higher effort makes the model write more reasoning tokens, which are billed as output. To see whether this is worth it, we sent the same request 10 times at each effort level. An answer counts as correct if it equals 399 / 13, or about 30.69, even when written as a fraction.

| Effort | Correct answers (of 10) | Average reasoning tokens | Average output tokens | Average cost per request (USD) |
|---|---:|---:|---:|---:|
| `none` | 0 | 0 | 7.0 | 0.0000071 |
| `low` | 10 | 50.7 | 62.4 | 0.0000348 |
| `medium` | 10 | 87.8 | 98.2 | 0.0000527 |
| `high` | 10 | 92.4 | 103.6 | 0.0000554 |

Without reasoning, the model is the cheapest, but it was wrong in all 10 requests, and nothing in the response tells you so. From `low` up, every answer was correct, yet `medium` cost about 50% more than `low`, and `high` about 60% more. For this problem, `low` is the best choice: it is the cheapest level that was always correct. Harder problems may need more effort, so test your own task before choosing.

Reasoning cannot make up for a request that does not say what you want. [Prompting](prompting) is about writing requests that do.

<Quiz hw="hw1" id="Q11">

**Q11** (0.2 pts): For what kind of task would you turn reasoning off, and for what kind would you use a high effort? Give an example of each, and explain your choice.

</Quiz>

## References

1. Source: [src/reasoning.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/reasoning.py).
2. [Reasoning models](https://developers.openai.com/api/docs/guides/reasoning), OpenAI documentation.
3. [List comprehensions](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions), Python documentation.
