---
title: Prompt Caching
status: done
---

# Prompt Caching

Many requests start with the same long text, such as instructions, reference documents, or examples. Sending it again and paying full price for it each time would be wasteful, so the API does **prompt caching**: it remembers the start of a request, called a **prefix**, and reuses it when a later request begins with exactly the same prefix. Caching is automatic, and it only applies to prefixes of at least 1,024 tokens, which is why the short requests on the other pages always show 0 cached tokens.

## Prefix

Let us send three unrelated questions as three separate requests. All of them use the same long `instructions`, which describe Captain Redbeard and his pirate ship [Salty Gull](https://github.com/emory-courses/nlp-essentials/blob/main/dat/pirate_captain.txt) in about 1,070 tokens. The function `read()` loads them from a file:

```python showLineNumbers
def read(path: str) -> str:
    with open(path) as fin:
        return fin.read()
```

* L1: `path` is the path of a text file. The function returns the content of the file as a string.
* L2-3: `open(path)` [opens the file](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files) at `path` and returns a file object, which `as fin` names `fin`, and `fin.read()` returns the whole content of the file as a string. The `with` statement is a [context manager](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement): it closes the file automatically when the block ends, even if an error occurs.

The function `ask()` sends one question together with the instructions:

```python showLineNumbers
from openai import OpenAI
from openai.types.responses import Response

def ask(client: OpenAI, instructions: str, question: str) -> Response:
    return client.responses.create(
        model='gpt-6-luna',
        instructions=instructions,
        input=question,
        reasoning={'effort': 'none'},
        max_output_tokens=300
    )
```

* L2: [`Response`](https://developers.openai.com/api/reference/python/resources/responses) is the class of the object that `client.responses.create()` returns, the `response` of the earlier pages. It is imported here only for the return annotation of `ask()`.
* L4: `client` is the one created in [LLM API](llm-api), `instructions` is the text that all requests share, and `question` is the question to ask. The function returns the whole response, so that its `usage` can be read.

The run prints the `input_tokens` of each request, followed by its `cached_tokens` and `cache_write_tokens`, in aligned columns:

<Run>

```python
persona = read('dat/pirate_captain.txt')
questions = ['Who is your first mate?', 'What does the cook put in the stew?', 'Where is the ship going?']

print(f"{'input':>6}  {'cached':>6}  {'write':>6}")
for question in questions:
    usage = ask(client, persona, question).usage
    print(f'{usage.input_tokens:>6}  {usage.input_tokens_details.cached_tokens:>6}  {usage.input_tokens_details.cache_write_tokens:>6}')
```

```text
 input  cached   write
  1074       0    1071
  1077    1061      13
  1074    1061      10
```

</Run>

`:>6` after a value in an f-string is a [format specification](https://docs.python.org/3/library/string.html#formatspec): it right-aligns the value in a field of 6 characters, so the columns line up (`:<6` would left-align it). The header uses `write` for `cache_write_tokens`.

The numbers show the caching in action:

* **Request 1:** `cache_write_tokens` is 1,071 and `cached_tokens` is 0. Nothing was in the cache yet, so the API saved the input up to the end of the question.
* **Requests 2 and 3:** `cached_tokens` is 1,061, so all of the instructions were read from the cache although the questions differ. The 13 and 10 tokens in `cache_write_tokens` are the new questions, which the API also saves in case a later request begins with the same instructions and question.

Expect different numbers when you run the example yourself. If you run it again while the prefix is still saved, even the first request reads the prefix from the cache.

The instructions are the prefix here only because they come first in the request. A prefix is simply the beginning of the request, whatever it contains, but it must end where a message ends: changing any part of the instructions means that none of them are reused. It can also extend into later messages, as in a [conversation](multi-turn-interactions).

:::info
Where the instructions go depends on the model. GPT-6 Luna puts `instructions` before the `input`, but GPT-6.2 and later models put them after it, where they are never cached. For those models, send the long text as a `developer` message at the start of the `input` instead (see [Roles](multi-turn-interactions#roles)).
:::

## Lifetime

A saved prefix is kept for at least 30 minutes by default, and every request that reads it renews the 30 minutes. This lifetime is called the **TTL** (time to live), and it can be set to 12 hours at a higher price for writing:

```python showLineNumbers
response = client.responses.create(
    model='gpt-6-luna',
    instructions='Captain Redbeard, 12-hour edition.\n\n' + persona,
    input='Say hello.',
    reasoning={'effort': 'none'},
    max_output_tokens=300,
    prompt_cache_options={'ttl': '12h'}
)
```

* L3: Use a slightly different version of the persona from the one above.
* L7: `prompt_cache_options` sets the TTL to `'12h'`. The default is `'30m'`.

The run prints how the written tokens are split by lifetime:

<Run>

```python
written = response.usage.input_tokens_details.cache_write_tokens_details
print('  12 hours:', written.ttl_12h_tokens, 'tokens')
print('30 minutes:', written.ttl_30m_tokens, 'tokens')
```

```text
  12 hours: 1078 tokens
30 minutes: 0 tokens
```

</Run>

All 1,078 written tokens are counted in `ttl_12h_tokens`. Without `prompt_cache_options`, they would be counted in `ttl_30m_tokens`. If you run it again within 12 hours, both counts are 0, because the prefix is read from the cache instead.

## Cost

Cached tokens are cheaper, and saved tokens are more expensive. The input of each request splits into three kinds of tokens, which are priced differently, and the input cost of a request is:

$$
\text{cost} = \frac{p_\text{cached} \cdot n_\text{cached} + p_\text{c-write} \cdot n_\text{c-write} + p_\text{other} \cdot n_\text{other}}{10^6}
$$

where $n_\text{input}$, $n_\text{cached}$ and $n_\text{c-write}$ are the `input_tokens`, `cached_tokens` and `cache_write_tokens` of the usage, $n_\text{other} = n_\text{input} - (n_\text{cached} + n_\text{c-write})$ is the rest of the input, which is neither cached nor written, and the $p$ terms are their prices per million tokens. GPT-6 Luna charges the following prices per million tokens:

* $p_\text{cached} = \text{\textdollar}0.01$ for cached input.
* $p_\text{c-write} = \text{\textdollar}0.125$ for tokens written to the cache for 30 minutes.
* $p_\text{c-write} = \text{\textdollar}0.25$ for tokens written to the cache for 12 hours.
* $p_\text{other} = \text{\textdollar}0.10$ for ordinary input.

The table below applies the equation to the three requests under each lifetime, assuming that every request uses it:

| Request | Input | Cached | C-Write | Other | 30m | 12h | None |
|:---:|---:|---:|---:|:---:|:---:|:---:|:---:|
| 1 | 1,074 | 0 | 1,071 | 3 | \$0.0001342 | \$0.0002681 | \$0.0001074 |
| 2 | 1,077 | 1,061 | 13 | 3 | \$0.0000125 | \$0.0000142 | \$0.0001077 |
| 3 | 1,074 | 1,061 | 10 | 3 | \$0.0000122 | \$0.0000134 | \$0.0001074 |
| Total | | | | | \$0.0001589 | \$0.0002956 | \$0.0003225 |

Input, Cached, C-Write and Other are the token counts defined above. 30m, 12h and None are the input costs with a 30-minute cache, a 12-hour cache, and no caching.

The first request costs more with caching, because writing to the cache costs 25% more than ordinary input for 30 minutes and 150% more for 12 hours. From the second request on, the instructions are read from the cache, and after three requests the 30-minute input cost is about half. The 12-hour cost is barely below no caching, because its writes cost twice as much as the 30-minute ones. It is worth paying only when more than 30 minutes can pass between requests, since frequent requests keep renewing the 30-minute cache. The output cost is the same either way.

The three questions on this page do not depend on each other. In a conversation, a question often builds on the earlier ones, although the model does not remember them. [Multi-turn Interactions](multi-turn-interactions) shows how to continue a conversation.

<Quiz hw="hw1" id="Q13">

**Q13** (0.2 pts): An assistant answers students' questions about a long course handbook. Each request contains the student's name and major, today's date, the handbook, the rules for answering, and the question. In what order would you put them to save the most with prompt caching, and why?

</Quiz>

## References

1. Source: [src/prompt_caching.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/prompt_caching.py).
2. [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching), OpenAI documentation.
3. [Responses](https://developers.openai.com/api/reference/python/resources/responses), OpenAI API reference for Python.
4. [Reading and writing files](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files), Python documentation.
5. [The with statement](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement), Python documentation.
6. [Format specification mini-language](https://docs.python.org/3/library/string.html#formatspec), Python documentation.
