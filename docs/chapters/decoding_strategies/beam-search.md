---
title: Beam Search
status: done
---

# Beam Search

import BeamSteps from '@site/src/components/BeamSteps';

The most probable next word does not always lead to the most probable text. Greedy search cannot take back a choice, so if a word turns out to be a dead end, it is too late. **Beam search** follows several texts at the same time, and drops those that fall behind.

## Beam

Beam search is a compromise between comparing all texts and following only one. At each step, it keeps the `k` most probable sequences, which are called the **beam**, and `k` is the **beam size**. Sequences are compared by their **score**, which is the [log probability](../language_models/sequence-probability#log-probabilities) of the words $w_3, \ldots, w_n$ that follow the two given words $w_1$ and $w_2$:

$$
\text{score}(w_1, \ldots, w_n) = \log \prod_{i=3}^{n} P(w_i|w_{i-2}, w_{i-1}) = \sum_{i=3}^{n} \log P(w_i|w_{i-2}, w_{i-1})
$$

A score closer to 0 means a more probable sequence. The animation shows a search with `k = 3` that starts from "_When they_". Use the buttons to follow it step by step:

<BeamSteps />

* In step 1, 11 words can follow "_When they_", and the three most probable ones stay. They are equally probable, so greedy search simply takes the first one it finds, "_were_".
* In step 2, each of the three is extended with every word that can follow it. The best three of all 234 results stay, no matter which path they come from: one continues "_came_", two continue "_had_", and none continues "_were_".
* In step 6, "_the Land of Oz_" takes the lead, but in step 8, "_the Emerald City_" is ahead again, and complete. A complete sequence keeps its probability, while the others can only get smaller.

After step 9, two sequences are complete, and only the third one still grows.

The function `beam_search()` repeats these steps until the requested length is reached:

```python showLineNumbers
import math
from src.trigram_model import END, Pair, Trigram

def beam_search(trigrams: Trigram, start: Pair, length: int, k: int) -> list[tuple[list[Pair], float]]:
    beams = [([start], 0.0)]
    for _ in range(length - 1):
        candidates = [(sequence, score) for sequence, score in beams if sequence[-1][1] == END]
        candidates += [(sequence + [curr], score + math.log(prob))
                       for sequence, score in beams if sequence[-1][1] != END
                       for curr, prob in trigrams[sequence[-1]].items()]
        beams = sorted(candidates, key=lambda beam: beam[1], reverse=True)[:k]
    return beams
```

* L4: The parameters are those of [`greedy_search()`](greedy-search#generation-loop), and the beam size `k`. The function returns up to `k` sequences, the most probable one first, each with its score.
* L7: A sequence whose last word is `END` is complete. It becomes a candidate as it is, without a new word, and competes with the longer ones. The search itself goes on, because other sequences may still grow.
* L8: Append the new pair `curr` (from L10) to the sequence, and add the logarithm of its probability to the score. This is the same as multiplying the probabilities.
* L9: Take only the sequences that are not complete.
* L10: Go through every pair that can follow the last one. `END` can be the word of such a pair, so this is also where a sequence gets its end. A sequence that stays in the beam without `END` grows until the requested length is reached.
* L11: Sort all candidates by their scores, and keep the best `k`.

The next run continues "_When they_" once with greedy search and once with beam search, to compare the texts that they find. Both use the same [trigram model](trigram-model#estimation) with [`END`](trigram-model#end-of-text), and the beam size is 3, as in the animation:

<Run>

```python
from src.greedy_search import greedy_search
from src.ngram_models import BOOKS, read_paragraphs
from src.trigram_model import add_boundaries, join_pairs, trigram_estimation

training = add_boundaries(read_paragraphs(BOOKS[:6]))
trigrams = trigram_estimation(training)
start = ('When', 'they')
print('greedy:', join_pairs(greedy_search(trigrams, start, 15)))
for pairs, score in beam_search(trigrams, start, 15, 3):
    print(f'{score:>6.2f}: {join_pairs(pairs)}')
```

```text
greedy: When they were all made of wood , and the Tin Woodman , " said the
 -8.39: When they came to the Emerald City . " [END]
 -9.53: When they came to the Land of Oz . " [END]
-17.63: When they came to the Land of Oz , and the Tin Woodman , " said
```

</Run>

* Greedy search continues with "_were_", and slides into the loop of the previous page.
* Beam search finds a complete sentence that begins with "_came_".

<Quiz hw="hw4" id="Q3">

**Q3** (0.2 pts): In the animation, all sequences of the beam begin with the same words from step 3 on. In what application would this be a problem, and why?

</Quiz>

## Complexity

To be sure of finding the most probable text, we could compare all possible texts, which is called **exhaustive search**. Whether this is possible depends on its **complexity**, which says how the work of a method grows with the size of the input. Complexity is written as $O(\ldots)$, which leaves out constant factors. 

The table compares the strategies by the number of sequences they look at, for a vocabulary of $V$ tokens, a text of $n$ tokens and a beam size of $k$. The last column counts them for the last run, where our trigram model continues "_When they_" up to 15 pairs, with a beam size of 3:

| Strategy | Complexity | "When they" |
|---|:---:|---:|
| Greedy search | $O(n \cdot V)$ | 1,679 |
| Beam search | $O(n \cdot k \cdot V)$ | 2,999 |
| Exhaustive search | $O(V^n)$ | 336 trillion |

The complexity assumes that every token of the vocabulary can come next. In our model, only the words that it has seen after the last two can follow, which are far fewer. Even so, a program that checks 9 million texts per second would need more than a year for all 336 trillion. An LLM can choose from all of its tokens: with a vocabulary of 200,000, there are about $10^{530}$ texts of 100 tokens.

Every added token multiplies the work of exhaustive search, so no computer can finish it, except for very short texts. The work of beam search grows only in proportion to the length, like that of greedy search.

The price is that beam search is **approximate**: it can drop the beginning of the most probable text, and never find out.

## Greedy vs. Beam

One example can be luck, so we compare both strategies on many beginnings. The function `common_starts()` finds the pairs of words that begin the most paragraphs:

```python showLineNumbers
from collections import Counter

def common_starts(paragraphs: list[list[str]], n: int) -> list[Pair]:
    starts = [(words[1], words[2]) for words in paragraphs if len(words) > 8]
    counts = Counter(start for start in starts if start[0].isalpha() and start[1].isalpha())
    return [start for start, _ in counts.most_common(n)]
```

* L3: `paragraphs` is the training text with `INIT` and `END`, and `n` is how many pairs to return. The function returns the most common first two words, starting with the most common pair.
* L4: `words[0]` is `INIT`, so the text begins with `words[1]`. Paragraphs of six words or fewer are skipped, because many of them are headings.
* L5: Keep only pairs of two words, without punctuation marks.

The next run lets both strategies continue the 40 most common beginnings with up to 14 words, with a beam size of 5, and prints some of the results:

<Run>

```python
starts = common_starts(training, 40)
greedy = {start: join_pairs(greedy_search(trigrams, start, 15)) for start in starts}
beam = {start: join_pairs(beam_search(trigrams, start, 15, 5)[0][0]) for start in starts}
for start in [('So', 'Dorothy'), ('They', 'were'), ('They', 'now'), ('With', 'this'), ('But', 'the')]:
    print('greedy:', greedy[start])
    print('  beam:', beam[start])
    print()
for name, texts in [('greedy', greedy), ('beam', beam)]:
    print(f'{name:>6}: {sum(text.endswith(END) for text in texts.values())} of {len(texts)} texts are complete')
```

```text
greedy: So Dorothy ran to the Emerald City . " [END]
  beam: So Dorothy dried her eyes . [END]

greedy: They were all made of wood , and the Tin Woodman , " said the Scarecrow
  beam: They were greatly surprised . [END]

greedy: They now bade farewell to her , and the Tin Woodman , " said the Scarecrow
  beam: They now moved on again . [END]

greedy: With this he sharpened to a small sack stuffed with straw , and the Tin Woodman
  beam: With this gracious speech Glinda dismissed the adventurers gathered once more . [END]

greedy: But the Scarecrow , " said the Scarecrow , " said the Scarecrow , " said
  beam: But the Scarecrow . [END]

greedy: 12 of 40 texts are complete
  beam: 39 of 40 texts are complete
```

</Run>

* Greedy search ends most texts in the middle of a loop, or in a phrase that it uses again and again, such as "_the Emerald City_".
* Beam search completes almost all of them, and many are good sentences, such as "_They were greatly surprised ._"
* Not all are. "_But the Scarecrow ._" is only a fragment. When we read all 40 texts, about 16 were like it.

The model is the same in both cases. The better sentences were there all the time, but greedy search did not find them.

## Limits

If a small beam is better than greedy search, is a larger one better still? The next run continues "_When they_" with three beam sizes:

<Run>

```python
for k in [3, 10, 25]:
    pairs, score = beam_search(trigrams, ('When', 'they'), 15, k)[0]
    print(f'k = {k:>2}: {score:.2f} {join_pairs(pairs)}')
```

```text
k =  3: -8.39 When they came to the Emerald City . " [END]
k = 10: -7.55 When they again started upon their journey . [END]
k = 25: -5.53 When they arrived . [END]
```

</Run>

* With `k = 3`, "_again_" is dropped in step 1, because other words are more probable there. With `k = 10`, it stays, and leads to a more probable text.
* With `k = 25`, beam search finds the most probable of all 336 trillion texts. We know this from a separate exact search, because beam search itself cannot tell.

A higher score does not mean a better text, however. "_When they arrived ._" has the highest score mainly because it is short: every word multiplies the probability by a number that is at most 1, so a text that stops early has an advantage, even if it says less.

To see whether this is a general problem, the next run compares four beam sizes by the average length of the 40 texts, and shows how one of them changes:

<Run>

```python
for k in [1, 5, 25, 100]:
    texts = {start: join_pairs(beam_search(trigrams, start, 15, k)[0][0]).removesuffix(' ' + END) for start in starts}
    average = sum(len(text.split()) for text in texts.values()) / len(texts)
    print(f"k = {k:>3}: {average:>4.1f} words  {texts['With', 'this']}")
```

```text
k =   1: 13.8 words  With this he sharpened to a small sack stuffed with straw , and the Tin Woodman
k =   5:  5.9 words  With this gracious speech Glinda dismissed the adventurers gathered once more .
k =  25:  5.1 words  With this he fancied he heard .
k = 100:  5.0 words  With this speech .
```

</Run>

* With `k = 1`, beam search is the same as greedy search.
* The larger beams find more probable texts, but these are shorter and not better. "_With this speech ._" is not even a sentence.

This also happens to much stronger models. [Stahlberg and Byrne](https://arxiv.org/abs/1908.10090) searched for the most probable translations of a neural translation model. For more than half of the sentences, the most probable translation was an empty one. A beam that is not too large works well partly because it does not find these texts.

A common remedy is **length normalization**, which corrects the score for the length of the text, in the simplest case by dividing it by the number of words. A long text then no longer loses only because it is long. [Google](https://arxiv.org/abs/1609.08144) used such a correction in its translation system.

Beam search therefore finds better texts than greedy search, but the most probable text is not always the best one. [Sampling](sampling) stops searching, and lets chance decide.

<Quiz hw="hw4" id="Q4">

**Q4** (0.2 pts): Beam search has worked well for machine translation, but it is rarely used for chat. What is different about the two tasks?

</Quiz>

## References

1. Source: [src/beam_search.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/beam_search.py).
2. [On NMT Search Errors and Model Errors: Cat Got Your Tongue?](https://arxiv.org/abs/1908.10090), Stahlberg and Byrne, EMNLP, 2019.
3. [Google's Neural Machine Translation System: Bridging the Gap between Human and Machine Translation](https://arxiv.org/abs/1609.08144), Wu et al., arXiv, 2016.
