---
title: Constrained Decoding
status: done
---

# Constrained Decoding

**Constrained decoding** removes the words that are not allowed before one is chosen. The model still decides, but only among the words that fit. What a rule forbids can then never be written, whatever its probability.

## Allowed Words

The function `constrain()` works like top-k and top-p. The difference is that a rule decides what to keep, not the probability:

```python showLineNumbers
from src.trigram_model import Pair

def constrain(probs: dict[Pair, float], allowed: set[Pair]) -> dict[Pair, float]:
    kept = {pair: prob for pair, prob in probs.items() if pair in allowed}
    total = sum(kept.values())
    return {pair: prob / total for pair, prob in kept.items()}
```

* L3: `probs` has the probabilities of the next pairs, and `allowed` is the set of pairs that may be written. The function returns the allowed pairs with probabilities that add up to 1, or an empty dictionary if there are none.

A first use is the loop of [Greedy Search](greedy-search#repetition). The function `greedy_no_repeat()` does not allow the same three words in a row twice:

```python showLineNumbers
from src.trigram_model import Trigram

def greedy_no_repeat(trigrams: Trigram, start: Pair, length: int) -> list[Pair]:
    sequence = [start]
    while len(sequence) < length and sequence[-1] in trigrams:
        probs = trigrams[sequence[-1]]
        used = {curr for prev, curr in zip(sequence, sequence[1:]) if prev == sequence[-1]}
        probs = constrain(probs, probs.keys() - used)
        if not probs: break
        sequence.append(max(probs, key=probs.get))
    return sequence
```

* L3: The parameters and the result are those of `greedy_search()`.
* L7: `used` has the pairs that have already followed the last pair in this text. Two neighboring pairs are three words in a row.
* L8: Allow all other pairs. `-` removes the items of one set from another.

The next run compares both functions on the beginning "_When they_", and on the 40 common beginnings from [Beam Search](beam-search#greedy-vs-beam), with up to 60 words:

<Run>

```python
from collections import Counter
from src.greedy_search import greedy_search
from src.ngram_models import BOOKS, read_paragraphs
from src.trigram_model import END, add_boundaries, join_pairs, trigram_estimation

training = add_boundaries(read_paragraphs(BOOKS[:6]))
trigrams = trigram_estimation(training)
counts = Counter((words[1], words[2]) for words in training if len(words) > 8 and words[1].isalpha() and words[2].isalpha())
starts = [start for start, _ in counts.most_common(40)]
for name, search in [('greedy', greedy_search), ('no repeat', greedy_no_repeat)]:
    texts = [search(trigrams, start, 59) for start in starts]
    print(f"{name:>9}: {join_pairs(search(trigrams, ('When', 'they'), 27))}")
    print(f"{'':>9}  {sum(text[-1][1] == END for text in texts)} of {len(texts)} texts are complete")
```

```text
   greedy: When they were all made of wood , and the Tin Woodman , " said the Scarecrow , " said the Scarecrow , " said the Scarecrow ,
           12 of 40 texts are complete
no repeat: When they were all made of wood , and the Tin Woodman , " said the Scarecrow , " replied the Scarecrow . " [END]
           40 of 40 texts are complete
```

</Run>

The loop is gone, without any random choice, and every text comes to an end. The texts are still not good, but the rule was not meant to make them good. It only guarantees that no three words in a row appear twice.

<Quiz hw="hw4" id="Q8">

**Q8** (0.2 pts): Suppose that an LLM is never allowed to write the same sequence of three tokens twice in an answer. For what kinds of answers would this rule do harm, and why?

</Quiz>

## Form

Many rules depend on what has been written so far. As an example, every text shall be a line of dialogue in this form, where the speaker is one of eight characters:

> " _any words_ " said _name_ .

To follow it, we have to remember which part of the form comes next. Each such point is called a **state**. The function `next_state()` says which words are allowed in each state, and to which state they lead:

```python showLineNumbers
NAMES = {'Dorothy', 'Ozma', 'Tiktok', 'Tip', 'Zeb', 'Billina', 'Polychrome', 'Jinjur'}

def next_state(state: str, word: str) -> str | None:
    match state, word:
        case 'start', '"': return 'quote'
        case 'quote', '"': return 'verb'
        case 'quote', _ if word != END: return 'quote'
        case 'verb', 'said': return 'name'
        case 'name', _ if word in NAMES: return 'period'
        case 'period', '.': return 'end'
        case 'end', '[END]': return 'done'
    return None
```

* L3: `state` is the current state, and `word` is a word that could be written. The function returns the next state, or `None` if the word is not allowed.
* L4: `match` can compare two values at once.
* L6-7: Within the quote, a second quotation mark ends it, and any other word continues it, except `END`. The `if` after a pattern is a [guard](https://docs.python.org/3/tutorial/controlflow.html#match-statements): the case applies only if its condition is true.

The function `constrain_form()` keeps the pairs whose second word is allowed in a state:

```python showLineNumbers
def constrain_form(probs: dict[Pair, float], state: str) -> dict[Pair, float]:
    return constrain(probs, {pair for pair in probs if next_state(state, pair[1])})
```

* L1: `probs` has the probabilities of the next pairs, and `state` is the current state. The function returns the same as `constrain()`.

Sometimes nothing is left. If a quotation ends with a period and a quotation mark, "_said_" has to come next, but it never follows these two in the books, so the trigram model does not know it there. As in [Interpolation](../language_models/smoothing#interpolation), a shorter context helps: "_said_" often follows a quotation mark alone. The function `constrained_sample()` therefore uses the bigram model whenever the trigram model has no allowed word:

```python showLineNumbers
import random
from src.ngram_models import Bigram

def constrained_sample(trigrams: Trigram, bigrams: Bigram, start: Pair, rng: random.Random) -> list[Pair]:
    sequence, state = [start], next_state('start', start[1])
    while state != 'done':
        prev = sequence[-1][1]
        shorter = {(prev, curr): prob for curr, prob in bigrams[prev].items()}
        probs = constrain_form(trigrams.get(sequence[-1], {}), state) or constrain_form(shorter, state)
        if not probs: break
        sequence.append(rng.choices(list(probs), weights=probs.values())[0])
        state = next_state(state, sequence[-1][1])
    return sequence
```

* L4: `trigrams` and `bigrams` are models of the same text, `start` is a pair whose second word is a quotation mark, and `rng` is a random number generator. The function returns the pairs that were written, with `start` included.
* L8: Write the probabilities of the bigram model as pairs, so that they have the same form as those of the trigram model.
* L9: An empty dictionary counts as false, so `or` takes the second one if the first one is empty. `get()` returns an empty dictionary for a pair that the trigram model does not know.
* L10: Stop if the bigram model has no allowed word either.

<Run>

```python
from src.ngram_models import bigram_estimation
from src.sequence_probability import INIT

bigrams = bigram_estimation(training)
start = (INIT, '"')
rng = random.Random(1)
for _ in range(6): print(join_pairs(constrained_sample(trigrams, bigrams, start, rng)[1:]))
```

```text
" They may kick , " said Tip . [END]
" You can hardly imagine the size of its water and threw it upon every side . The Guardian of the bank and gazed thoughtfully at the little one . " said Polychrome . [END]
" I could only say " said Tip . [END]
" Will your folks worry ? " said Dorothy . [END]
" To ' Know Thyself ' is sometimes used as a beautiful Princess whom everyone loves dearly . She faced the intruders in their wagon . " said Dorothy . [END]
" Run along , little fox - king , whose hunger had been , my dear , " said Dorothy . [END]
```

</Run>

Every line has the form, but the longer ones make no more sense than before. To see how much the constraint does, the function `fits()` checks whether a text has the form:

```python showLineNumbers
def fits(sequence: list[Pair]) -> bool:
    state = 'start'
    for _, word in sequence:
        state = next_state(state, word)
        if state is None: return False
    return state == 'done'
```

* L1: `sequence` is a text whose first pair begins with `INIT`. The function returns whether it follows the form from the beginning to the end.

<Run>

```python
from src.sampling import sample

rng = random.Random(0)
texts = {
    'sampling without the form': [sample(trigrams, start, 300, rng) for _ in range(1000)],
    'sampling with the form': [constrained_sample(trigrams, bigrams, start, rng) for _ in range(1000)],
    'paragraphs of the books': [list(zip(words, words[1:])) for words in training]
}
for name, sequences in texts.items():
    print(f'{name:>25}: {sum(map(fits, sequences)):>3} of {len(sequences):>5,} fit')
```

```text
sampling without the form:  11 of 1,000 fit
   sampling with the form: 993 of 1,000 fit
  paragraphs of the books:  68 of 8,499 fit
```

</Run>

* Without the constraint, very few texts have the form, although all of them begin with a quotation mark. It is rare in the books too.
* With the constraint, almost all of them have it. The others stopped too early, because even the bigram model had no allowed word. An LLM needs no second model for this, because it gives every token of its vocabulary some probability.

<Quiz hw="hw4" id="Q9">

**Q9** (0.2 pts): Instead of a constraint, you could let an LLM write freely, check the form of the result, and ask again if it is wrong. What is the advantage of each way?

</Quiz>

## Structured Output

This is how an LLM can guarantee the form of its answer. [Structured Output](../large_language_models/structured-output#json-schema) uses a JSON schema, and a complete answer always matches it. A request in the prompt could not promise that, because the model might still choose a wrong token. [OpenAI](https://openai.com/index/introducing-structured-outputs-in-the-api/) describes the method: the schema is turned into a grammar, and after every token, the grammar tells which tokens are allowed next. The probability of all others is set to 0.

Leaving spaces aside, the allowed tokens for the schema of the founding of Emory would change like this:

| Written so far | Allowed next |
|---|---|
| `{"name": "Emory University", ` | Only the beginning of `"year"` |
| `{"name": "Emory University", "year": ` | Digits or a minus sign, but no quotation mark |
| `{"name": "Emory University", "year": 1836` | Another digit, or a comma |

* A JSON object can contain other objects, to any depth, and each of them must be closed. A fixed list of states like ours cannot count them, so a grammar is needed.
* The rules of a schema are about words or characters, while a model chooses tokens. The system has to work out which of the many thousand tokens fit at each point. [Willard and Louf](https://arxiv.org/abs/2307.09702) show how to prepare this before the text is written.

A constraint checks only the form. The year has to be a number, but any number will do, and the same is true for our dialogues, in which any nonsense may stand between the quotation marks. [Decoding Strategies in LLMs](decoding-strategies-in-llms) shows what this means for the answers of an LLM, and what else can be done with its probabilities.

## References

1. Source: [src/constrained_decoding.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/constrained_decoding.py).
2. [Introducing Structured Outputs in the API](https://openai.com/index/introducing-structured-outputs-in-the-api/), OpenAI, 2024.
3. [Efficient Guided Generation for Large Language Models](https://arxiv.org/abs/2307.09702), Willard and Louf, 2023.
4. [match statements](https://docs.python.org/3/tutorial/controlflow.html#match-statements), Python documentation.
