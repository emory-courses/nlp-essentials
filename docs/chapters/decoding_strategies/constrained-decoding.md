---
title: Constrained Decoding
status: done
---

# Constrained Decoding

**Constrained decoding** removes the words that are not allowed before one is chosen. The model still decides, but only among the words that fit. What a rule forbids can then never be written, whatever its probability.

## Structured Output

The most common use of constrained decoding is [Structured Output](../large_language_models/structured-output#json-schema), where the answer of an LLM is JSON that follows a schema, so that a program can read it. A request in the prompt cannot guarantee this, because the model might still choose a wrong token. With a constraint, only the tokens that fit the schema can be chosen at each point.

Leaving spaces aside, these are the allowed tokens at three points of the answer about the founding of Emory:

| Written so far | Allowed next |
|---|---|
| `{"name": "Emory University", ` | Only the beginning of `"year"` |
| `{"name": "Emory University", "year": ` | Digits or a minus sign, but no quotation mark |
| `{"name": "Emory University", "year": 1836` | Another digit, or a comma |

What is allowed changes with every token, so the system has to check it again at each step.

<Quiz hw="hw4" id="Q8">

**Q8** (0.2 pts): In the table, only one text is allowed at some points of the answer, while the model has a real choice at others. How could a system use this to write its answers faster?

</Quiz>

## JSON Records

To see how this works, let us teach our trigram model to write JSON. The Oz books are full of dialogue, such as `" Of course , " said Dorothy`. The function `to_records()` turns each of these quotations into a record with two fields, the speaker and the quote:

```python showLineNumbers
NAMES = {'Dorothy', 'Ozma', 'Tiktok', 'Tip', 'Zeb', 'Billina', 'Polychrome', 'Jinjur'}
VERBS = {'said', 'asked', 'replied', 'answered', 'cried', 'exclaimed'}

def to_records(paragraphs: list[list[str]]) -> list[list[str]]:
    records = []
    for words in paragraphs:
        marks = [i for i, word in enumerate(words) if word == '"']
        for begin, end in zip(marks[::2], marks[1::2]):
            quote, after = words[begin + 1:end], words[end + 1:end + 3]
            if quote and len(after) == 2 and after[0] in VERBS and after[1] in NAMES:
                records.append(['{', '"speaker"', ':', '"', after[1], '"', ',', '"quote"', ':', '"'] + quote + ['"', '}'])
    return records
```

* L4: `paragraphs` are the paragraphs of the books. The function returns one record for each quotation, as a list of words.
* L7: `marks` has the positions of all quotation marks in a paragraph.
* L8: `marks[::2]` has the first, third, fifth, ... mark, which begin the quotations, and `marks[1::2]` has the marks that end them.
* L9: `quote` has the words between the two marks, and `after` the two words that follow.
* L10: Keep the quotation only if a verb such as "_said_" and one of the eight names follow it.

The next run trains the model on these records, and lets it write five of its own with [`sample()`](sampling#text-quality):

<Run>

```python
import random
from src.ngram_models import BOOKS, read_paragraphs
from src.sampling import sample
from src.sequence_probability import INIT
from src.trigram_model import add_boundaries, join_pairs, trigram_estimation

training = add_boundaries(to_records(read_paragraphs(BOOKS[:6])))
trigrams = trigram_estimation(training)
start = (INIT, '{')
print(f'{len(training)} records, such as:')
print(' '.join(training[0][1:-1]))
print()

rng = random.Random(0)
print('Written by the model:')
for _ in range(5): print(join_pairs(sample(trigrams, start, 300, rng)[1:]))
```

```text
780 records, such as:
{ "speaker" : " Dorothy " , "quote" : " Oh , dear ! Oh , dear ! " }

Written by the model:
{ "speaker" : " Dorothy " , "quote" : " But justice prevailed at the birthday celebration , too , " } [END]
{ "speaker" : " Dorothy " , "quote" : " The firm of Smith & Tinker made a very good job of you , if you will allow me to deliver you into her hands ? " } [END]
{ "speaker" : " Tiktok " , "quote" : " Dorothy " , "quote" : " Dorothy " , "quote" : " So am I , " } [END]
{ "speaker" : " But we 're gone , for now there is no excuse for my doing the same scrape ourselves , " } [END]
{ "speaker" : " That is very undig ' n ' fied , " } [END]
```

</Run>

* All five are valid JSON, but only the first two have the right form. The third has several quotes, and the last two have a sentence where the name of the speaker belongs.
* The model only sees the last two words. After a colon and a quotation mark, it cannot know which of the two fields it is in.

An LLM sees the whole text, so it makes such mistakes much more rarely. A program that reads millions of answers needs a guarantee, however.

## Allowed Words

The function `constrain()` works like [top-k and top-p](sampling#top-k-and-top-p). The difference is that a rule decides what to keep, not the probability:

```python showLineNumbers
from src.trigram_model import Pair

def constrain(probs: dict[Pair, float], allowed: set[Pair]) -> dict[Pair, float]:
    kept = {pair: prob for pair, prob in probs.items() if pair in allowed}
    total = sum(kept.values())
    return {pair: prob / total for pair, prob in kept.items()}
```

* L3: `probs` has the probabilities of the next pairs, and `allowed` is the set of pairs that may be written. The function returns the allowed pairs with probabilities that add up to 1, or an empty dictionary if there are none.

The next run applies it to the point where the model made its mistakes. After a colon and a quotation mark, only names are allowed:

<Run>

```python
from src.ngram_models import top

probs = trigrams[':', '"']
names = constrain(probs, {pair for pair in probs if pair[1] in NAMES})
print(f"{'':>7}  {'free':>5}  {'only names':>10}")
for pair, prob in top(probs, 5): print(f'{pair[1]:>7}  {prob:>5.3f}  {names.get(pair, 0):>10.3f}')
```

```text
          free  only names
Dorothy  0.316       0.630
      I  0.072       0.000
    Tip  0.051       0.102
   Ozma  0.040       0.081
Billina  0.034       0.068
```

</Run>

"_I_" can no longer be chosen. "_Dorothy_" is still about six times as probable as "_Tip_", as in the model.

This rule is right for the speaker, but wrong for the quote. We therefore have to remember which part of the form comes next. Each such point is called a **state**. The function `next_state()` says which words are allowed in each state, and to which state they lead:

```python showLineNumbers
from src.trigram_model import END

FORM = ['{', '"speaker"', ':', '"', 'NAME', '"', ',', '"quote"', ':', '"', 'FIRST', 'REST', '}', END]

def next_state(state: int, word: str) -> int | None:
    match FORM[state]:
        case 'NAME' if word in NAMES: return state + 1
        case 'FIRST' if word not in NAMES | {'"', END}: return state + 1
        case 'REST' if word not in {'"', END}: return state
        case 'REST' if word == '"': return state + 1
        case token if word == token: return state + 1
    return None
```

* L3: `FORM` lists the parts of a record. Most of them are exact words. `NAME`, `FIRST` and `REST` stand for the speaker, the first word of the quote, and all other words of it. A state is a position in this list.
* L5: `state` is the current state, and `word` is a word that could be written. The function returns the next state, or `None` if the word is not allowed.
* L7: The `if` after a pattern is a [guard](https://docs.python.org/3/tutorial/controlflow.html#match-statements): the case applies only if its condition is true.
* L8: A quote may not begin with a name. The model could otherwise take it for the speaker again, and would not know how to end the record.
* L9: Any other word continues the quote, so the state stays the same.
* L10: A quotation mark ends the quote.
* L11: `token` matches every other part, and `word` must be exactly the same.

The function `constrained_sample()` is the loop of `sample()`, with the constraint in place of the temperature, top-k and top-p:

```python showLineNumbers
from src.trigram_model import Trigram

def constrained_sample(trigrams: Trigram, start: Pair, rng: random.Random) -> list[Pair]:
    sequence, state = [start], next_state(0, start[1])
    while state < len(FORM):
        probs = trigrams[sequence[-1]]
        probs = constrain(probs, {pair for pair in probs if next_state(state, pair[1]) is not None})
        sequence.append(rng.choices(list(probs), weights=probs.values())[0])
        state = next_state(state, sequence[-1][1])
    return sequence
```

* L3: `trigrams` is a model of the records, `start` is the pair of `INIT` and the opening brace, and `rng` is a random number generator. The function returns the pairs that were written, with `start` included.
* L7: Keep only the pairs whose second word is allowed in the current state.
* L9: Go to the next state.

<Run>

```python
rng = random.Random(0)
for _ in range(5): print(join_pairs(constrained_sample(trigrams, start, rng)[1:]))
```

```text
{ "speaker" : " Dorothy " , "quote" : " To - morrow morning , " } [END]
{ "speaker" : " Dorothy " , "quote" : " Of course , " } [END]
{ "speaker" : " Dorothy " , "quote" : " You need n't worry , my dear , " } [END]
{ "speaker" : " Tiktok " , "quote" : " We 're here for good and all , " } [END]
{ "speaker" : " Dorothy " , "quote" : " Only one thing can be done ? " } [END]
```

</Run>

All five have the right form. To see how much the constraint does, the function `fits()` checks whether a text has the form:

```python showLineNumbers
def fits(sequence: list[Pair]) -> bool:
    state = 0
    for _, word in sequence:
        state = next_state(state, word)
        if state is None: return False
    return state == len(FORM)
```

* L1: `sequence` is a text whose first pair begins with `INIT`. The function returns whether it follows the form from the beginning to the end.

<Run>

```python
rng = random.Random(0)
texts = {
    'without constraint': [sample(trigrams, start, 300, rng) for _ in range(1000)],
    'with constraint': [constrained_sample(trigrams, start, rng) for _ in range(1000)]
}
for name, sequences in texts.items():
    print(f'{name:>18}: {sum(map(fits, sequences)):>5,} of {len(sequences):,} fit')
```

```text
without constraint:   246 of 1,000 fit
   with constraint: 1,000 of 1,000 fit
```

</Run>

Without the constraint, only a quarter of the records can be used. With it, all of them can, although the model is the same.

<Quiz hw="hw4" id="Q9">

**Q9** (0.2 pts): Instead of a constraint, you could let an LLM write freely, check the form of the result, and ask again if it is wrong. What is the advantage of each way?

</Quiz>

## Grammars and Tokens

LLMs use the same method, as [OpenAI](https://openai.com/index/introducing-structured-outputs-in-the-api/) describes: after every token, the system works out which tokens are allowed next, and sets the probability of all others to 0. Two things are harder than in our example:

* A JSON object can contain other objects, to any depth, and each of them must be closed. A fixed list of states like ours cannot count them, so the schema is turned into a **grammar**: a set of rules that can refer to each other and to themselves. For example, an object consists of fields, and the value of a field can be another object.
* The rules of a schema are about words or characters, while a model chooses tokens. The system has to work out which of the many thousand tokens fit at each point. [Willard and Louf](https://arxiv.org/abs/2307.09702) show how to prepare this before the text is written.

A constraint checks only the form. The year of a founding has to be a number, but any number will do, and the same is true for our records, in which any nonsense may stand in the quote. [Decoding Strategies in LLMs](decoding-strategies-in-llms) shows what this means for the answers of an LLM, and what else can be done with its probabilities.

## References

1. Source: [src/constrained_decoding.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/constrained_decoding.py).
2. [Introducing Structured Outputs in the API](https://openai.com/index/introducing-structured-outputs-in-the-api/), OpenAI, 2024.
3. [Efficient Guided Generation for Large Language Models](https://arxiv.org/abs/2307.09702), Willard and Louf, 2023.
4. [match statements](https://docs.python.org/3/tutorial/controlflow.html#match-statements), Python documentation.
