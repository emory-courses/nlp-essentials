---
title: Decoding Strategies in LLMs
status: done
---

# Decoding Strategies in LLMs

An LLM writes with the same loop as the n-gram models of this chapter: it calculates the probabilities of the next token, a decoding strategy chooses one, and the process starts again. The provider of an API runs this loop, but some of its settings are open to you.

## Context

[Greedy Search](greedy-search#repetition) got caught in loops with the trigram model. Is this the fault of the strategy, or of a model that sees only two words? To find out, we use GPT-6 Luna with the same strategy. The function `ask()` sends a request with any settings, using the `client` from [LLM API](../large_language_models/llm-api#first-request):

```python showLineNumbers
from openai import OpenAI

def ask(client: OpenAI, instructions: str, question: str, **settings) -> str:
    response = client.responses.create(
        model='gpt-6-luna',
        reasoning={'effort': 'none'},
        instructions=instructions,
        input=question,
        **settings
    )
    return response.output_text.strip()
```

* L3: `instructions` say what to do, and `question` is the text of the user. `**settings` collects [all other named arguments](https://docs.python.org/3/tutorial/controlflow.html#keyword-arguments) in a dictionary, such as `temperature=0.5`. The function returns the answer.
* L6: GPT-6 Luna lets us change `temperature` and `top_p` only without reasoning. With reasoning, a request with `top_p` fails, and so does one with a `temperature` other than the default of 1.
* L9: Pass the collected arguments on to the API.

The function `continue_text()` runs the loop of greedy search, but it shows GPT-6 Luna only the last two words each time, as if it were a trigram model:

```python showLineNumbers
from src.pattern_based_tokenization import tokenize_pattern

def continue_text(client: OpenAI, start: str, length: int) -> list[str]:
    sequence = start.split()
    while len(sequence) < length:
        answer = ask(client, 'Continue the text of the user. Write only the next word or punctuation mark.', ' '.join(sequence[-2:]), temperature=0)
        if not answer: break
        sequence.append(tokenize_pattern(answer)[0])
    return sequence
```

* L3: `start` has the first two words, and `length` is the largest number of words in the text. The function returns the words, with the first two included.
* L6: With a `temperature` of 0, the model takes its most probable token, as greedy search does.
* L8: Keep only the first word, in case the model writes more than one.

The next run compares this with a single request, in which the model sees the whole text before each token:

<Run>

```python
for start in ['When they', 'So Dorothy']:
    print('last two words:', ' '.join(continue_text(client, start, 12)))
    print('whole text:    ', start, ask(client, 'Continue the text of the user until the end of the sentence. Write only what comes next, without repeating the text.', start, temperature=0))
    print()
```

```text
last two words: When they arrived . . . . . . . . .
whole text:     When they arrived, the room was already empty.

last two words: So Dorothy Gale , force majeure clause . . . . .
whole text:     So Dorothy Gale was swept away from Kansas by a cyclone and landed in the magical Land of Oz.

```

</Run>

* With two words of context, GPT-6 Luna gets stuck too, although it has learned from far more text than six books.
* With the whole text, the same strategy gives a good sentence. Greedy search is only as good as the probabilities that it gets, and these depend on how much the model can see.

This is not an exact comparison. A real trigram model chooses the word that most often follows the last two in its training text. GPT-6 Luna is trained to follow instructions, so it chooses the most probable answer to our whole request, which has the instruction in addition to the two words.

Greedy search can be risky for an LLM too. [Holtzman et al.](https://arxiv.org/abs/1904.09751) found that a phrase usually becomes more probable each time a neural language model repeats it, so a loop feeds itself. The makers of [Qwen3](https://huggingface.co/Qwen/Qwen3-8B), an open-weight model, warn against greedy search when the model reasons, because it can lead to "endless repetitions".

## Settings

The API has a `temperature` between 0 and 2, and `top_p`. It has no setting for top-k, which is common for open-weight models instead. The [documentation](https://developers.openai.com/api/reference/resources/responses/methods/create) recommends changing only the temperature or top-p, not both. One answer says little about a random choice, so the function `ask_many()` sends the same request several times:

```python showLineNumbers
from concurrent.futures import ThreadPoolExecutor

def ask_many(client: OpenAI, n: int, instructions: str, question: str, **settings) -> list[str]:
    with ThreadPoolExecutor(10) as pool:
        return list(pool.map(lambda _: ask(client, instructions, question, **settings), range(n)))
```

* L3: `n` is the number of requests, and the other parameters are those of `ask()`. The function returns the `n` answers.
* L4-5: A [thread pool](https://docs.python.org/3/library/concurrent.futures.html#threadpoolexecutor) sends up to 10 requests at the same time, so that we do not have to wait for each answer before the next request.

Let us ask for a new character 20 times at each of four temperatures:

<Run>

```python
from collections import Counter

for temperature in [0, 0.5, 1, 2]:
    names = Counter(ask_many(client, 20, 'Reply with the name only.', 'Suggest one name for a new character in an Oz book.', temperature=temperature))
    print(f'temperature {temperature}, different names: {len(names)}')
    for name, count in names.most_common(3): print(f'{count:>4} {name}')
    print()
```

```text
temperature 0, different names: 1
  20 Poppy Thistledown

temperature 0.5, different names: 11
   4 Pipwick
   3 Poppy Bramblewick
   3 Poppy Gale

temperature 1, different names: 15
   3 Poppy Bramblewick
   2 Mira Moonwhistle
   2 Pipwick

temperature 2, different names: 19
   2 Bramblewick
   1 Briar Wizzle
   1 Bramblewink

```

</Run>

* At 0, all 20 answers are the same. This is not guaranteed: in another run, 6 of the 20 were different. The probabilities can differ slightly between two equal requests, which is enough if two tokens are almost equally probable.
* The higher the temperature, the more names there are. If you do not set it, the temperature is 1, so the same question can get a different answer each time.

The next run sends the same request with three values of `top_p` instead, while the temperature stays at 1:

<Run>

```python
for top_p in [0.1, 0.5, 0.9]:
    names = Counter(ask_many(client, 20, 'Reply with the name only.', 'Suggest one name for a new character in an Oz book.', top_p=top_p))
    print(f'top_p {top_p}, different names: {len(names)}')
    for name, count in names.most_common(3): print(f'{count:>4} {name}')
    print()
```

```text
top_p 0.1, different names: 4
  11 Pipwick
   5 Poppy Gale
   3 Liora Gale

top_p 0.5, different names: 8
   8 Pipwick
   5 Liora Gale
   2 Poppy Gale

top_p 0.9, different names: 17
   4 Liora Gale
   1 Tansy Twinkletoes
   1 Marigold Gale

```

</Run>

* The lower `top_p` is, the fewer names there are, because fewer tokens are left to choose from. In two more runs, there were 2 to 3 names at 0.1, 7 to 8 at 0.5, and 12 to 15 at 0.9.
* Both settings can therefore make the answers more or less varied. If you do not set `top_p`, it is 1, and no token is removed.

<Quiz hw="hw4" id="Q10">

**Q10** (0.2 pts): A company sets the temperature of its support assistant to 0, because the assistant must never tell a customer anything wrong. What does this setting achieve, and what does it not?

</Quiz>

## Constraints

A JSON schema can list the values that are allowed, with `enum`. The function `choice()` creates the setting for such a list, in the form of [Structured Output](../large_language_models/structured-output#json-schema):

```python showLineNumbers
def choice(options: list[str]) -> dict:
    schema = {
        'type': 'object',
        'properties': {'answer': {'type': 'string', 'enum': options}},
        'required': ['answer'],
        'additionalProperties': False
    }
    return {'format': {'type': 'json_schema', 'name': 'choice', 'schema': schema, 'strict': True}}
```

* L1: `options` are the answers that the model may give. The function returns the value for the `text` parameter of the API.

The next run asks who wrote the first Oz book, with two lists of options. The second one does not have the right answer:

<Run>

```python
import json

for options in [['L. Frank Baum', 'Lewis Carroll', 'Mark Twain'], ['Lewis Carroll', 'Mark Twain', 'Jules Verne']]:
    answers = ask_many(client, 20, 'Answer the question.', 'Who wrote The Wonderful Wizard of Oz?', text=choice(options))
    print('options:', ', '.join(options))
    for name, count in Counter(json.loads(answer)['answer'] for answer in answers).most_common(): print(f'{count:>4} {name}')
    print()
```

```text
options: L. Frank Baum, Lewis Carroll, Mark Twain
  20 L. Frank Baum

options: Lewis Carroll, Mark Twain, Jules Verne
  13 Lewis Carroll
   5 Jules Verne
   2 Mark Twain

```

</Run>

* With the right answer in the list, the model always finds it.
* Without it, the model still has to choose one of the options, and every answer is wrong. The form is perfect each time, and nothing in the answer tells a program that something went wrong.

<Quiz hw="hw4" id="Q11">

**Q11** (0.2 pts): You use an LLM to sort customer reviews into "positive" and "negative", with a constraint that allows only these two labels. What can go wrong, and how would you change the form so that your program notices it?

</Quiz>

## Majority Vote

Different answers to the same question look like a disadvantage, but they can also be used. In a **majority vote**, we ask several times, and take the answer that appears most often. The idea is that there are many ways to make a mistake, but the right ways all lead to the same result. If the model writes its steps before each answer, this is known as [self-consistency](https://arxiv.org/abs/2203.11171). The function `vote()` counts the answers:

```python showLineNumbers
def vote(answers: list[str]) -> tuple[str, float]:
    answer, count = Counter(answers).most_common(1)[0]
    return answer, count / len(answers)
```

* L1: `answers` are the answers to one question. The function returns the most common one, and its share of all answers.

We try it on two calculations that are hard for GPT-6 Luna without reasoning. Each is asked 20 times in two ways: the model writes only the number, or it writes its steps first. The steps are ordinary text here, not [reasoning tokens](../large_language_models/reasoning):

<Run>

```python
direct = 'Reply with the number only.'
steps = 'Calculate step by step in at most 5 short lines. Write only the final number on the last line.'
for expression in ['(33 * 41 + 6) / 26', '(4817 * 293 - 66) / 47']:
    gold = f'{eval(expression):.2f}'
    print(f'{expression} = {gold}')
    for name, instructions in [('direct', direct), ('steps', steps)]:
        answers = ask_many(client, 20, instructions, f'What is {expression}? Round to 2 decimals.', temperature=1)
        numbers = [answer.split()[-1].replace(',', '') for answer in answers]
        answer, share = vote(numbers)
        print(f'{name:>7}: {numbers.count(gold):>2} of 20 right, vote {answer} ({share:.0%})')
    print()
```

```text
(33 * 41 + 6) / 26 = 52.27
 direct: 16 of 20 right, vote 52.27 (80%)
  steps: 20 of 20 right, vote 52.27 (100%)

(4817 * 293 - 66) / 47 = 30027.98
 direct:  0 of 20 right, vote 30019.87 (5%)
  steps: 13 of 20 right, vote 30027.98 (65%)

```

</Run>

* **First calculation, direct:** the vote helps, because the right answer is the most common one. The 16 right answers win against 4 wrong ones.
* **Second calculation, direct:** all 20 answers are different, and none is right. The share of 5% shows that the model is guessing.
* **With steps:** the model is right much more often, and the vote is right in both cases. In the second one, it corrects 7 wrong answers.

These results are not guaranteed, even for the same question, because each answer is still a random choice. We sent two of the four cases again:

* **First calculation, direct:** in two more groups of 20 requests, 11 and 8 answers were right, instead of 16. In the group with 8, a wrong answer was more common, so the vote was wrong.
* **Second calculation, with steps:** in another run, only 5 answers were right, instead of 13. 10 answers agreed on the same wrong number, so this vote was wrong too.

A vote can make the right answer more likely, but it does not guarantee it.

A vote also costs as much as all of its answers together. Here, one answer with steps is better than a vote over 20 direct ones, so a better prompt should come first, and the vote second.

<Quiz hw="hw4" id="Q12">

**Q12** (0.2 pts): For what kind of request can you not use a majority vote, although the answers differ? What could you do with several answers instead?

</Quiz>

## Chance and Explanation

With greedy search, there is always a simple reason why a word was written: it was the most probable one. With sampling, a part of the reason is chance: if two words were equally likely, not even the developers of a model can give a better reason why it wrote one and not the other. In return, the texts come closer to those of people in repetition and length, as the numbers in [Text Quality](sampling#text-quality) show.

All strategies of this chapter have one thing in common: they can only choose among the probabilities that they are given. An n-gram model takes these from a table of words, but an LLM calculates them, and it cannot calculate with words. [Distributional Semantics](/chapters/distributional_semantics/overview) shows how a word becomes numbers that say something about its meaning.

## References

1. Source: [src/decoding_strategies_in_llms.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/decoding_strategies_in_llms.py).
2. [Self-Consistency Improves Chain of Thought Reasoning in Language Models](https://arxiv.org/abs/2203.11171), Wang et al., ICLR, 2023.
3. [Create a model response](https://developers.openai.com/api/reference/resources/responses/methods/create), OpenAI API reference.
4. [Keyword arguments](https://docs.python.org/3/tutorial/controlflow.html#keyword-arguments), Python documentation.
5. [ThreadPoolExecutor](https://docs.python.org/3/library/concurrent.futures.html#threadpoolexecutor), Python documentation.
6. [The Curious Case of Neural Text Degeneration](https://arxiv.org/abs/1904.09751), Holtzman et al., ICLR, 2020.
7. [Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B), model card, Alibaba.
