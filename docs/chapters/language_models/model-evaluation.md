---
title: Model Evaluation
status: done
---

# Model Evaluation

**Model evaluation** measures how well a model does its job, so that we can choose the best of several models and say how good it is. The result is only fair if the text on which a model is measured had no influence on it, neither on its counts nor on its settings.

## Data Split

The data is split into three sets:

* The **training set** is the text from which a model learns.
* The **development set** is used to compare models and to choose their settings, such as the weight of the interpolation.
* The **evaluation set**, also called the test set, is used to measure the final model, after all choices are made.

On the pages before, all six books were the training text. Here, we set aside the sixth one as the development set:

```python showLineNumbers
from src.ngram_models import BOOKS, read_paragraphs

training = read_paragraphs(BOOKS[:5])
development = read_paragraphs(BOOKS[5:6])
evaluation = read_paragraphs(BOOKS[6:])
```

* L3-5: The training set is the first five books, the development set is the sixth, The Emerald City of Oz, and the evaluation set is Tik-Tok of Oz.

<Run>

```python
for name, paragraphs in [('training', training), ('development', development), ('evaluation', evaluation)]:
    print(f'{name:>11}: {sum(len(words) for words in paragraphs):>7,} words')
```

```text
   training: 251,322 words
development:  66,809 words
 evaluation:  60,365 words
```

</Run>

The training set is by far the largest, because a model needs as much text as possible to learn from, while the other two only have to be large enough for a reliable measurement.

## Model Comparison

We compare unigrams and bigrams with [Laplace smoothing](smoothing#laplace-smoothing), and bigrams with [interpolation](smoothing#interpolation) for five weights. All of them have to learn from the same text, so the function `build_models()` trains them together:

```python showLineNumbers
from collections.abc import Callable
from src.ngram_models import bigram_estimation
from src.sequence_probability import add_init
from src.smoothing import bigram_smoothing, interpolated_bigram, smoothed_bigram, smoothed_unigram, unigram_smoothing

def build_models(paragraphs: list[list[str]]) -> dict[str, Callable[[str, str], float]]:
    unigrams, bigrams = unigram_smoothing(paragraphs), bigram_estimation(add_init(paragraphs))
    laplace = bigram_smoothing(add_init(paragraphs))
    models = {
        'unigram, Laplace': lambda prev, curr: smoothed_unigram(unigrams, curr),
        'bigram, Laplace': lambda prev, curr: smoothed_bigram(laplace, prev, curr)
    }
    for weight in [0.1, 0.3, 0.5, 0.7, 0.9]:
        models[f'bigram, weight {weight}'] = lambda prev, curr, weight=weight: interpolated_bigram(bigrams, unigrams, prev, curr, weight)
    return models
```

* L6: `paragraphs` is the text to train on. The function returns a dictionary from the name of each model to a function that takes a previous word and a current word and returns a probability, as `perplexity()` needs it.
* L9-14: In the names, `weight` is $\lambda$, the weight of the bigram model in the interpolation.
* L14: `weight=weight` saves the current weight in each `lambda`. Without it, all five would use the last weight, 0.9, because a `lambda` [looks up a variable only when it is called](https://docs.python.org/3/faq/programming.html#why-do-lambdas-defined-in-a-loop-with-different-values-all-return-the-same-result).

Let us train the models on the training set, and measure their [perplexity](entropy-and-perplexity#perplexity) on both the training set and the development set:

<Run>

```python
from src.entropy_and_perplexity import perplexity

print(f"{'':<18}  {'training':>8}  {'development':>11}")
for name, model in build_models(training).items():
    print(f'{name:<18}  {perplexity(model, training):>8.0f}  {perplexity(model, development):>11.0f}')
```

```text
                    training  development
unigram, Laplace         475          567
bigram, Laplace          666         1008
bigram, weight 0.1       162          326
bigram, weight 0.3        86          229
bigram, weight 0.5        60          196
bigram, weight 0.7        47          188
bigram, weight 0.9        39          215
```

</Run>

* With interpolation and a weight of 0.7, the same bigrams are three times better than the unigram model on the development set. How a model is smoothed matters more here than how much context it uses.
* On the training set, the perplexity keeps falling as the bigrams get more weight, so we would choose 0.9. The pairs of the training set are exactly the ones that the model counted, so these numbers do not show how it does on a new text.
* On the development set, which the models have never seen, 0.7 is best. Too much weight on the unigrams wastes the context, and too much on the bigrams leaves too little for unseen pairs.

[Smoothing](smoothing#smoothed-bigrams) showed that Laplace smoothing moves too much probability to unseen pairs, but one result is still surprising: with it, the bigram model is the worst of all, although it knows the previous word and the unigram model does not. The probabilities of three pairs show why:

<Run>

```python
models = build_models(training)
names = ['unigram, Laplace', 'bigram, Laplace', 'bigram, weight 0.7']
print(f"{'':>19}", *[f'{name:>19}' for name in names])
for prev, curr in [('Emerald', 'City'), ('said', 'the'), ('Polychrome', 'at')]:
    label = f'P({curr} | {prev})'
    print(f'{label:>18}:', *[f'{models[name](prev, curr):>19.4f}' for name in names])
```

```text
                       unigram, Laplace     bigram, Laplace  bigram, weight 0.7
 P(City | Emerald):              0.0009              0.0199              0.6967
     P(the | said):              0.0526              0.0527              0.2843
P(at | Polychrome):              0.0041              0.0001              0.0012
```

</Run>

* The `*` before a list [passes its items to `print()` one by one](https://docs.python.org/3/tutorial/controlflow.html#unpacking-argument-lists), as if they were written as separate arguments.
* **Known pairs:** in the training set, 582 of the 1,517 words after "_said_" are "_the_", which is 38%. Laplace smoothing adds one count for each of the 9,541 words of the vocabulary, so only 5% is left. This is no better than the unigram model, which does not look at "_said_" at all. Even "_City_" after "_Emerald_", which is almost certain, gets only 2%.
* **Unseen pairs:** "_at_" never follows "_Polychrome_" in the training set. The unigram model still knows that "_at_" is a common word, but Laplace smoothing treats it like any other word that never followed, so its probability is about 40 times lower.
* The bigram model with Laplace smoothing therefore gains little from the pairs that it knows, and loses a lot on those that it does not. Interpolation avoids both: it keeps most of the probability of a known pair, and uses the unigram model for the rest.

## Final Evaluation

We chose 0.7 because it fits the development set best, so the perplexity there no longer shows how the model does on a text that had no influence on it. This is what the evaluation set is for. Before we use it, the sixth book can join the training set, because all choices are made, and more text makes a better model. The next run measures the chosen model and the two models with Laplace smoothing, which have no weight to choose, with five and with six training books:

<Run>

```python
five, six = build_models(training), build_models(training + development)
print(f"{'':<18}  {'5 books':>7}  {'6 books':>7}")
for name in names:
    print(f'{name:<18}  {perplexity(five[name], evaluation):>7.0f}  {perplexity(six[name], evaluation):>7.0f}')
```

```text
                    5 books  6 books
unigram, Laplace        667      665
bigram, Laplace        1216     1188
bigram, weight 0.7      251      237
```

</Run>

* The order of the three models is the same as on the development set, with Laplace-smoothed bigrams last again, so interpolation also works best on a text that was not used to choose the weight. The final result of our best model is a perplexity of 237.
* One more book helps the unigram model very little, but it lowers the perplexity of the chosen model from 251 to 237. There are far more different pairs than different words, so a bigram model needs more text to see them.

Splitting the data into these three sets is common for all models that learn from data.

Our best model still chooses as if among 237 words each time, because it sees only one word of context. [Language Models in LLMs](language-models-in-llms) looks at a model that sees the whole text before the next word.

<Quiz hw="hw3" id="Q11">

**Q11** (0.2 pts): A company shows that its new LLM has a very low perplexity on a famous novel. Why does this say little about the quality of the model, and which text would you use instead?

</Quiz>

## References

1. Source: [src/model_evaluation.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/model_evaluation.py).
2. [N-gram Language Models](https://web.stanford.edu/~jurafsky/slp3/3.pdf), Speech and Language Processing (3rd ed. draft), Jurafsky and Martin, 2026.
3. [Lambdas in a loop](https://docs.python.org/3/faq/programming.html#why-do-lambdas-defined-in-a-loop-with-different-values-all-return-the-same-result), Python documentation.
4. [Unpacking argument lists](https://docs.python.org/3/tutorial/controlflow.html#unpacking-argument-lists), Python documentation.
