---
title: Word2Vec
status: done
---

# Word2Vec

[**Word2Vec**](https://arxiv.org/abs/1301.3781) learns the vectors of words by training a small neural network to predict which words appear near each other. Nobody has to label anything, because every text already shows which words are neighbors. This is known as **self-supervised learning**, and LLMs learn from plain text in the same way. Some texts call it unsupervised, because no person writes the answers.

## Skip-gram

Word2Vec comes in two versions. **Continuous bag of words** (CBOW) predicts a word from the words around it, and **skip-gram** predicts the words around it from the word:

![CBOW takes the neighbors followed, the, of and yellow, and predicts road. Skip-gram takes road and predicts each of the four neighbors](/img/distributional_semantics/skip-gram.svg)

Both use the vectors from [Text as Vectors](distributional-hypothesis#text-as-vectors):

| | Input | What the network has to predict |
|---|---|---|
| CBOW | the context vector of one use of the word, divided by the number of neighbors | the word, as a one-hot vector |
| Skip-gram | the word, as a one-hot vector | the context vector of the word |

The two versions are mirror images. CBOW takes the neighbors of one use of a word at a time, and its name says that their order does not matter, as in any bag of words. For skip-gram, the neighbors can be added up over the whole text first, so the matrix of [context vectors](distributional-hypothesis#context-vectors) has all its training data: the row of "_road_" says how often each word is its neighbor.

CBOW is the more natural task for people: it fills in a blank, as we did with "_I sat on a \_\__" in [Distributional Hypothesis](distributional-hypothesis). Skip-gram makes less sense as a language exercise, because nobody can guess the words around "_road_" from this word alone. Still, in the [original experiments](https://arxiv.org/abs/1301.3781), its vectors answered 55% of the questions about meaning correctly, and those of CBOW only 24%. On questions about grammar, CBOW was slightly better, with 64% against 59%. [Later work](https://arxiv.org/abs/2012.15332) found that a mistake in popular programs had held CBOW back, and that both can work equally well. What seems natural to people is therefore not a good guide to what a machine learns from.

We build skip-gram, because its training data fits into one matrix. Its network is the one with a hidden layer from [Neural Networks](neural-networks#hidden-layer), but without relu:

$$
h = xA \qquad P = \mathrm{softmax}(hB)
$$

Without relu, the hidden layer cannot separate anything that a single matrix could not, but here it has another purpose: it is small. The network has only a few numbers for each word, instead of thousands of counts, and must make its predictions from them.

The input $x$ is the one-hot vector of a word, so $xA$ simply takes one row of $A$. This row is the **word embedding**, the vector that we want. The output $P$ has a probability for every word of the vocabulary to be a neighbor.

Gradient descent with a single learning rate works poorly here, because frequent words have much larger gradients than rare ones. [Adagrad](https://jmlr.org/papers/v12/duchi11a.html) adapts the step for each weight, by dividing its gradient by the size of all gradients that it has had so far:

```python showLineNumbers
import numpy as np

def adagrad(weights: np.ndarray, gradient: np.ndarray, squares: np.ndarray):
    squares += gradient ** 2
    weights -= 0.1 * gradient / np.sqrt(squares + 1e-8)
```

* L3: `weights` is a matrix to improve, `gradient` is its gradient, and `squares` has the sum of the squared gradients of each weight, which starts at 0. The function returns nothing, because `+=` and `-=` change the arrays themselves.
* L4: Add the new squared gradients to the sums.
* L5: Divide each gradient by the square root of its sum. Large gradients are divided by a large number and small ones by a small number, so rare words take steps of a similar size as frequent ones. The `1e-8` avoids a division by zero.

:::info
[Adam](https://arxiv.org/abs/1412.6980), a common method for training LLMs, builds on the same idea. The sums of Adagrad only grow, so its steps become smaller and smaller. Adam replaces each sum with a running average, in which old gradients count less and less. It also averages the gradients themselves, so that a single unusual example does not change the direction much.
:::

The function `skip_gram()` trains the network:

```python showLineNumbers
from src.neural_networks import softmax

def skip_gram(X: np.ndarray, counts: np.ndarray, size: int, steps: int, seed: int) -> tuple[np.ndarray, list[float]]:
    rng = np.random.default_rng(seed)
    A = rng.normal(0, 0.1, (X.shape[1], size)).astype(np.float32)
    B = rng.normal(0, 0.1, (size, counts.shape[1])).astype(np.float32)
    squares_A, squares_B = np.zeros_like(A), np.zeros_like(B)
    totals, losses = counts.sum(axis=1, keepdims=True), []
    for _ in range(steps):
        H = X @ A
        probs = softmax(H @ B)
        losses.append(-(counts * np.log(probs)).sum() / counts.sum())
        error = probs * totals - counts
        gradient_A, gradient_B = X.T @ (error @ B.T), H.T @ error
        adagrad(A, gradient_A, squares_A)
        adagrad(B, gradient_B, squares_B)
    return A, losses
```

* L3: `X` has the input vector of each word in its rows, and `counts` has the [context vectors](distributional-hypothesis#context-vectors) as a matrix, which says how often each word is a neighbor of each other word. `size`, `steps` and `seed` are those of `train_network()`. The function returns $A$ and the loss of every step.
* L5-6: Start with small random weights, a row of `size` numbers for each word in $A$, and a column for each word in $B$.
* L7: The sums for Adagrad start at 0. `np.zeros_like()` returns an array of zeros with the same shape.
* L12: The average loss over all pairs of neighbors.
* L13: The error, as before. "_road_" has many neighbors, not a single right answer, so its probabilities are multiplied by its number of neighbors and compared with the counts.
* L14: The gradients of `train_network()`, without relu. They are not divided by the number of examples, because Adagrad ignores the overall size of a gradient.

Let us train 50 numbers per word on the first six Oz books, with four neighbors on each side:

<Run>

```python
from src.distributional_hypothesis import context_vectors, vocabulary
from src.latent_semantic_analysis import most_similar, to_matrix
from src.ngram_models import BOOKS, read_paragraphs

paragraphs = [[word.lower() for word in words] for words in read_paragraphs(BOOKS[:6])]
vocab = vocabulary(paragraphs, 5)
counts = to_matrix(context_vectors(paragraphs, vocab, 4), len(vocab))
one_hot = np.eye(len(vocab), dtype=np.float32)
embeddings, losses = skip_gram(one_hot, counts, 50, 200, 2)
for step in [1, 10, 100, 200]: print(f'step {step:>3}: loss {losses[step - 1]:.2f}')
```

```text
step   1: loss 8.19
step  10: loss 5.72
step 100: loss 5.52
step 200: loss 5.49
```

</Run>

* [`np.eye()`](https://numpy.org/doc/stable/reference/generated/numpy.eye.html) returns a matrix with 1 on the diagonal and 0 everywhere else. Its first row has the 1 at the first position, its second row at the second position, and so on, so the rows are the one-hot vectors of all words.
* This takes about 10 seconds. At first, all 3,606 words are about equally probable, and the loss is $-\log \frac{1}{3606} = 8.19$.
* The loss stays high, because nobody can say exactly which words will appear near "_road_".

:::info
The original Word2Vec was made for billions of words, where a softmax over the whole vocabulary would be too slow. With [negative sampling](https://arxiv.org/abs/1310.4546), it only learns to tell real neighbors from a few random words.
:::

<Quiz hw="hw5" id="Q6">

**Q6** (0.2 pts): Nobody can guess the words around "road" from this word alone, so skip-gram gives its network a task that it can never solve well. Why does the network still learn good vectors from this task?

</Quiz>

## Word Embeddings

The rows of $A$ are the embeddings, so we can search for similar words with [`most_similar()`](latent-semantic-analysis#word-embeddings-from-books) again. [Latent Semantic Analysis](latent-semantic-analysis) made embeddings from the same six books, also with 50 numbers per word, so we can compare the nearest neighbors of both methods:

<Run>

```python
from src.latent_semantic_analysis import document_term_matrix, lsa

_, lsa_vectors = lsa(document_term_matrix(paragraphs, vocab), 50)
for word in ['road', 'said', 'walked', 'green', 'dorothy']:
    print(f'{word}:')
    for name, vectors in [('LSA', lsa_vectors), ('Word2Vec', embeddings)]:
        found = most_similar(vectors, vocab, vectors[vocab[word]], 5)[1:]
        print(f'  {name:>8}:', '  '.join(f'{other:<{width}}  {similarity:.2f}' for (other, similarity), width in zip(found, [8, 9, 10, 12])))
    print()
```

```text
road:
       LSA: along     0.80  started    0.77  until       0.77  farther       0.76
  Word2Vec: path      0.80  trees      0.73  forest      0.71  valley        0.69

said:
       LSA: :         0.67  wow        0.58  nodding     0.57  thoughtfully  0.56
  Word2Vec: answered  0.92  replied    0.91  declared    0.86  remarked      0.84

walked:
       LSA: around    0.83  held       0.82  turned      0.81  over          0.80
  Word2Vec: ran       0.80  came       0.76  stepped     0.75  stood         0.75

green:
       LSA: marble    0.77  beautiful  0.74  emeralds    0.74  spectacles    0.74
  Word2Vec: blue      0.73  rich       0.72  marble      0.69  carved        0.69

dorothy:
       LSA: toto      0.75  gale       0.73  kansas      0.67  billina       0.67
  Word2Vec: she       0.87  billina    0.81  polychrome  0.74  girl          0.74

```

</Run>

* LSA often finds words from the same scenes: "_marble_" and "_spectacles_" belong to the green Emerald City, and "_Gale_" and "_Kansas_" are the last name and the home of Dorothy.
* Word2Vec often finds words that could take the place of the word: "_ran_" for "_walked_", "_replied_" for "_said_", or "_she_" for "_Dorothy_".
* Six books are little text, so some results are still odd, such as "_carved_" for "_green_".

In a [comparison on many tasks](https://aclanthology.org/P14-1023/), vectors learned by prediction were clearly better than vectors made from counts. [Later work](https://aclanthology.org/Q15-1016/) found that much of this advantage came from better settings, which improve vectors made from counts just as well. Embeddings are also hard to interpret: we could read the columns of [our small LSA example](latent-semantic-analysis#interpretable-vectors), but nobody can say what one of these 50 numbers stands for.

<Quiz hw="hw5" id="Q7">

**Q7** (0.2 pts): For "said", LSA finds words such as "nodding" and "thoughtfully", while Word2Vec finds "answered" and "replied". What differs in how the two methods choose the neighbors of a word, and why does this lead to such different results?

</Quiz>

## Vector Arithmetic

The differences between embeddings can have a meaning too. In the best-known example, the vector of "_king_" minus "_man_" plus "_woman_" is [closest to "_queen_"](https://arxiv.org/abs/1301.3781). The function `analogy()` does this calculation:

```python showLineNumbers
def analogy(vectors: np.ndarray, vocab: dict[str, int], a: str, b: str, c: str) -> list[str]:
    x, y, z = [vectors[vocab[word]] / np.linalg.norm(vectors[vocab[word]]) for word in (a, b, c)]
    return [word for word, _ in most_similar(vectors, vocab, x - y + z, 7) if word not in (a, b, c)][:4]
```

* L1: `vectors` has the embedding of each word of `vocab`, and `a`, `b` and `c` are the words of $a - b + c$. The function returns the four words closest to the result.
* L2: Divide each vector by its length, so that the three words count equally.
* L3: Leave out the three words themselves, which are usually among the closest.

<Run>

```python
for a, b, c in [('uncle', 'man', 'woman'), ('boy', 'he', 'she'), ('king', 'man', 'woman')]:
    print(f"{f'{a} - {b} + {c}':>19}:", '  '.join(f'{word:<{width}}' for word, width in zip(analogy(embeddings, vocab, a, b, c), [5, 7, 10, 6])).rstrip())
```

```text
uncle - man + woman: aunt   em       henry       mombi
     boy - he + she: girl   dorothy  polychrome  hen
 king - man + woman: witch  mombi    nome        glinda
```

</Run>

* The first two give the words that we expect. Em and Henry are the names of Dorothy's aunt and uncle.
* The third does not give "_queen_". Mombi is a witch in the books, and Glinda a sorceress. The nomes are a people who live underground, and their king is an important character.

These results depend on the random numbers at the start. In five trainings with different seeds, "_aunt_" and "_girl_" each came first four times, but "_queen_" only once.

<Quiz hw="hw5" id="Q8">

**Q8** (0.2 pts): In our embeddings, king - man + woman leads to witches instead of "queen". What does this tell you about where the vectors get their meaning, and why does it matter when a company uses embeddings to compare job applicants?

</Quiz>

## Limitations

Word2Vec has two limitations. The first is that it has no vector for a word that is not in its vocabulary, such as "_riverbank_", which appears only twice in the six books. [fastText](https://arxiv.org/abs/1607.04606) solves this with [subwords](../tokenization/subword-tokenization): it learns a vector for each piece of a word, and adds up the vectors of its pieces. The function `subwords()` lists them:

```python showLineNumbers
def subwords(word: str) -> list[str]:
    word = f'<{word}>'
    return [word[i:i + n] for n in (3, 4) for i in range(len(word) - n + 1)]
```

* L1: `word` is any word, known or not. The function returns all its pieces of 3 and 4 characters, such as `'<ri'`, `'riv'`, `'rive'` and `'er>'` for "_river_".
* L2: Mark the beginning and the end, so that the ending `er>` differs from `er` inside a word.

Unlike the subwords of BPE, these pieces overlap, and they are not learned from the text. The original also uses pieces of 5 and 6 characters, and the whole word.

To train them, we only change the input of `skip_gram()`. Instead of a single 1 for the word, each row of `X` now marks all of its pieces. This is a [document-term matrix](latent-semantic-analysis#document-term-matrix), with words as documents and pieces as terms. A new word then gets its vector as the sum of its pieces. The run trains the pieces, and finds the nearest neighbors of five words that are not in the vocabulary:

<Run>

```python
pieces = [subwords(word) for word in vocab]
piece_vocab = vocabulary(pieces, 1)
X = document_term_matrix(pieces, piece_vocab)
piece_embeddings, _ = skip_gram(X, counts, 50, 200, 2)
word_embeddings = X @ piece_embeddings
print(f'words: {X.shape[0]:,}, subwords: {X.shape[1]:,}')
print()
for word in ['riverbank', 'unhappily', 'sorcerers', 'magicians', 'swam']:
    vector = (document_term_matrix([subwords(word)], piece_vocab) @ piece_embeddings)[0]
    found = most_similar(word_embeddings, vocab, vector, 3)
    print(f'{word:>9}:', '  '.join(f'{other:<{width}}  {similarity:.2f}' for (other, similarity), width in zip(found, [8, 9, 11])))
```

```text
words: 3,606, subwords: 9,743

riverbank: bank      0.91  river      0.89  banks        0.68
unhappily: happily   0.89  wishing    0.64  helpless     0.64
sorcerers: sorcerer  0.86  sorceress  0.77  adventurers  0.73
magicians: magic     0.84  magical    0.78  officials    0.72
     swam: swallow   0.68  swallowed  0.63  heart        0.59
```

</Run>

* `piece_embeddings` has a vector for each piece. `X @ piece_embeddings` adds them up for each word.
* For the first four, the nearest neighbor is a related word, although none of them was used in training. "_swam_" does not: it shares three pieces with "_swallow_" (`<sw`, `swa` and `<swa`), but only `<sw` with "_swim_".

LLMs also work with subwords, but not in this way. Each token of an LLM has a single vector of its own, and the vectors of the tokens in a word are not simply added up.

The second limitation is that a word has the same vector wherever it appears. This is a problem for words with several meanings, such as "_bank_", which can be the side of a river or a company that lends money. All methods of this chapter so far give both of them a single vector. In our six books, all 10 uses mean the side of a river, but few texts are so consistent. The next chapter, [Sequence Modeling](/chapters/contextual_encoding/overview), shows how a word can get a different vector in each context.

Even so, embeddings are among the most useful tools for working with LLMs. [Distributional Semantics in LLMs](distributional-semantics-in-llms) uses them to find the passages in a collection of books that an LLM needs to answer a question.

<Quiz hw="hw5" id="Q9">

**Q9** (0.2 pts): To solve the problem with "bank", someone suggests giving each word one vector per meaning, as a dictionary lists its meanings. Why would this not be enough?

</Quiz>

## References

1. Source: [src/word2vec.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/word2vec.py).
2. [Efficient Estimation of Word Representations in Vector Space](https://arxiv.org/abs/1301.3781), Mikolov et al., ICLR Workshop, 2013.
3. [Corrected CBOW Performs as well as Skip-gram](https://arxiv.org/abs/2012.15332), İrsoy et al., Workshop on Insights from Negative Results in NLP, 2021.
4. [Distributed Representations of Words and Phrases and their Compositionality](https://arxiv.org/abs/1310.4546) (negative sampling), Mikolov et al., NeurIPS, 2013.
5. [Adaptive Subgradient Methods for Online Learning and Stochastic Optimization](https://jmlr.org/papers/v12/duchi11a.html) (Adagrad), Duchi et al., JMLR, 2011.
6. [Adam: A Method for Stochastic Optimization](https://arxiv.org/abs/1412.6980), Kingma and Ba, ICLR, 2015.
7. [Don't count, predict! A systematic comparison of context-counting vs. context-predicting semantic vectors](https://aclanthology.org/P14-1023/), Baroni et al., ACL, 2014.
8. [Improving Distributional Similarity with Lessons Learned from Word Embeddings](https://aclanthology.org/Q15-1016/), Levy et al., TACL, 2015.
9. [Enriching Word Vectors with Subword Information](https://arxiv.org/abs/1607.04606) (fastText), Bojanowski et al., TACL, 2017.
10. [numpy.eye()](https://numpy.org/doc/stable/reference/generated/numpy.eye.html), NumPy documentation.
