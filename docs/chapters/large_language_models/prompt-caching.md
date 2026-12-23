---
title: Prompt Caching
status: done
---

# Prompt Caching

Many requests start with the same long text, such as instructions, reference documents, or examples. Sending it again and paying full price for it each time would be wasteful, so the API does **prompt caching**: it remembers the start of a request, called a **prefix**, and reuses it when a later request begins with exactly the same prefix. Caching is automatic, and it only applies to prefixes of at least 1,024 tokens, which is why the short requests on the other pages always show 0 cached tokens.

## Prefix

The example sends three unrelated questions as three separate requests. All of them use the same long `instructions`, which describe Captain Redbeard and his pirate ship [Salty Gull](https://github.com/emory-courses/nlp-essentials/blob/main/dat/pirate_captain.txt) in about 1,070 tokens:

```python showLineNumbers
from openai.types.responses import Response

def read(path: str) -> str:
    with open(path) as fin:
        return fin.read()

def ask(client: OpenAI, instructions: str, question: str) -> Response:
    return client.responses.create(
        model='gpt-6-luna',
        instructions=instructions,
        input=question,
        reasoning={'effort': 'none'},
        max_output_tokens=300
    )

persona = read('dat/pirate_captain.txt')
questions = ['Who is your first mate?', 'What does the cook put in the stew?', 'Where is the ship going?']
```

* L1: [`Response`](https://developers.openai.com/api/reference/python/resources/responses) is the class of the object that `client.responses.create()` returns, the `response` of the earlier pages. It is imported here only for the return annotation of `ask()`.
* L3-5: Return the content of a text file as a string. `open(path)` [opens the file](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files) at `path` and returns a file object, which `as fin` names `fin`, and `fin.read()` returns the whole content of the file as a string. The `with` statement is a [context manager](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement): it closes the file automatically when the block ends, even if an error occurs.
* L7-14: Send one question with the given instructions, and return the whole response so that its `usage` can be read.
* L16-17: `persona` is the text of the file, and `questions` are the three questions.

The run prints the `input_tokens` of each request, followed by its `cached_tokens` and `cache_write_tokens`, in aligned columns:

<Run>

```python
print(f"{'input':>6} {'cached':>6} {'write':>6}")
for question in questions:
    usage = ask(client, persona, question).usage
    print(f'{usage.input_tokens:>6} {usage.input_tokens_details.cached_tokens:>6} {usage.input_tokens_details.cache_write_tokens:>6}')
```

```text
 input cached  write
  1074      0   1071
  1077   1061     13
  1074   1061     10
```

</Run>

* `:>6` after a value in an f-string is a [format specification](https://docs.python.org/3/library/string.html#formatspec): it right-aligns the value in a field of 6 characters, so the columns line up. The header uses `write` for `cache_write_tokens`.

The numbers show the caching in action:

* **Request 1:** `cache_write_tokens` is 1,071 and `cached_tokens` is 0. Nothing was in the cache yet, so the API saved the prefix for 30 minutes, the default lifetime.
* **Requests 2 and 3:** `cached_tokens` is 1,061, so almost all of the instructions were read from the cache although the questions differ. The count is slightly below the 1,071 written, because the API matches a saved prefix only at certain boundaries, and the few tokens after the last boundary are written again.

Expect different numbers when you run the example yourself. If you run it again within the lifetime of the saved prefix, 30 minutes by default, even the first request reads the prefix from the cache.

:::info

The instructions are the prefix here only because they come first in the request. A prefix is simply the beginning of the request, whatever it contains: it can be shorter than the instructions, or extend into later messages, as in a [conversation](multi-turn-interactions).

:::

## Lifetime

A saved prefix is kept for 30 minutes by default. This lifetime is called the **TTL** (time to live), and it can be set to 12 hours at a higher price for writing:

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

* L3: The new first line changes the start of the instructions, so the API writes a new prefix instead of reading the saved one.
* L7: `prompt_cache_options` sets the TTL to `'12h'`. The default is `'30m'`.

The run prints how the written tokens are split by lifetime:

<Run>

```python
print(response.usage.input_tokens_details.cache_write_tokens_details)
```

```text
InputTokensDetailsCacheWriteTokensDetails(ttl_12h_tokens=1078, ttl_30m_tokens=0)
```

</Run>

* All 1,078 written tokens are counted in `ttl_12h_tokens`. Without `prompt_cache_options`, they would be counted in `ttl_30m_tokens`.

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

* **Input**, **Cached**, **C-Write** and **Other** are the token counts defined above. **30m**, **12h** and **None** are the input costs with a 30-minute cache, a 12-hour cache, and no caching.

The first request costs more with caching, because writing to the cache costs 25% more than ordinary input for 30 minutes and 150% more for 12 hours. From the second request on, almost all of the instructions are read from the cache, and after three requests the 30-minute input cost is about half. The 12-hour cost is barely below no caching, because its writes cost twice as much, so it pays off only when the same prefix is reused over longer gaps or many more requests. The output cost is the same either way.

<Quiz topic="large_language_models" id="Q13">

**Q13**: Your instructions start with the line "The time is 14:03.", followed by 2,000 tokens of fixed text, and you send a request with these instructions every minute. Why do you get almost no cached tokens, and what would you change to get them?

</Quiz>

## References

1. Source: [src/prompt_caching.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/prompt_caching.py).
2. [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching), OpenAI documentation.
3. [Responses](https://developers.openai.com/api/reference/python/resources/responses), OpenAI API reference for Python.
4. [Reading and writing files](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files), Python documentation.
5. [The with statement](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement), Python documentation.
6. [Format specification mini-language](https://docs.python.org/3/library/string.html#formatspec), Python documentation.
