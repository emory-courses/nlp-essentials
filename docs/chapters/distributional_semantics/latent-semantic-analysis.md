---
title: Latent Semantic Analysis
status: done
---

# Latent Semantic Analysis

[**Latent semantic analysis**](https://doi.org/10.1002/(SICI)1097-4571(199009)41:6%3C391::AID-ASI1%3E3.0.CO;2-9) (LSA) turns word counts into short vectors for both documents and words. It counts which words appear in which documents, and then finds a small number of patterns that explain most of these counts. The patterns are called latent, which means hidden, because nobody names them in advance.

## Document-Term Matrix

LSA starts from a **document-term matrix**, which has a row for each document and a column for each word, also called a term. Each cell says how often the word appears in the document, so a row is the [bag of words](distributional-hypothesis#text-as-vectors) of its document. The matrix of context vectors is different: it has a row for each word, and counts its neighbors.

In a large collection of texts, almost all cells are 0, because a document has only a few of all words. The [sparse notation](distributional-hypothesis#text-as-vectors) of our Counters leaves out these zeros. The **dense notation** stores every number, also the zeros. We use it here, because it allows [NumPy](https://numpy.org/doc/stable/user/absolute_beginners.html), a package for calculations with matrices, to work with the whole matrix at once. Install it in the terminal of VS Code:

```bash
pip install numpy
```

The function `to_matrix()` turns the vectors of [Distributional Hypothesis](distributional-hypothesis) into a matrix of NumPy:

```python showLineNumbers
from collections import Counter

import numpy as np

def to_matrix(vectors: list[Counter[int]], size: int) -> np.ndarray:
    matrix = np.zeros((len(vectors), size), dtype=np.float32)
    for i, vector in enumerate(vectors):
        for j, count in vector.items(): matrix[i, j] = count
    return matrix
```

* L5: `vectors` are the results of `bag_of_words()` or `context_vectors()`, and `size` is the number of words in the vocabulary. The function returns a matrix with one row per vector.
* L6: Start with a matrix of zeros. `np.float32` stores each number in 4 bytes instead of 8, which saves memory.
* L7-8: Put each count in the row of its vector and the column of its word. `matrix[i, j]` is the number in row `i` and column `j`.

The function `document_term_matrix()` creates the matrix from the documents:

```python showLineNumbers
from src.distributional_hypothesis import bag_of_words

def document_term_matrix(documents: list[list[str]], vocab: dict[str, int]) -> np.ndarray:
    return to_matrix([bag_of_words(words, vocab) for words in documents], len(vocab))
```

* L3: `documents` are the texts as lists of words, and `vocab` has the position of each word, from [`vocabulary()`](distributional-hypothesis#text-as-vectors). The function returns the matrix with one row per document.

To see what LSA does, we use the 12 tiny documents of [latent_semantic_analysis.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/latent_semantic_analysis.txt), made up for this page. Each one combines a feeling, an animal with its sound, and in most cases a color. The matrix is small enough to print all of it:

<Run>

```python
from src.distributional_hypothesis import vocabulary

with open('dat/latent_semantic_analysis.txt') as fin:
    documents = [line.split() for line in fin]
vocab = vocabulary(documents, 1)
matrix = document_term_matrix(documents, vocab)
print(' ' * 20, *[f' {word}' for word in vocab])
for words, row in zip(documents, matrix): print(f"{' '.join(words):>20}", *[f'{count:>{len(word) + 1}.0f}' for word, count in zip(vocab, row)])
```

```text
                      barks  black  cat  dog  hate  love  meows  white
love white cat meows      0      0    1    0     0     1      1      1
love black cat meows      0      1    1    0     0     1      1      0
      love cat meows      0      0    1    0     0     1      1      0
hate white cat meows      0      0    1    0     1     0      1      1
hate black cat meows      0      1    1    0     1     0      1      0
      hate cat meows      0      0    1    0     1     0      1      0
love white dog barks      1      0    0    1     0     1      0      1
love black dog barks      1      1    0    1     0     1      0      0
      love dog barks      1      0    0    1     0     1      0      0
hate white dog barks      1      0    0    1     1     0      0      1
hate black dog barks      1      1    0    1     1     0      0      0
      hate dog barks      1      0    0    1     1     0      0      0
```

</Run>

## Singular Value Decomposition

The eight columns repeat a lot of information: a document with "_cat_" always has "_meows_" too, and never "_dog_". LSA uses a method from linear algebra, the **singular value decomposition** (SVD), to describe the same matrix with fewer columns. It splits the matrix $X$ into three parts, whose product gives $X$ back:

$$
X = U S V^T
$$

In a **matrix product** $AB$, the number in row $i$ and column $j$ is the dot product of row $i$ of $A$ and column $j$ of $B$. Each row of $A$ must therefore be as long as each column of $B$, and the result has the rows of $A$ and the columns of $B$. For example, a matrix with 12 rows and 8 columns times one with 8 rows and 5 columns gives 12 rows and 5 columns. In NumPy, this is `A @ B`.

The three parts are:

* $U$ has a row for each document.
* $S$ has the **singular values**, sorted from the largest to the smallest. Each one says how much of the matrix its pattern explains. In the formula, $S$ is a matrix with these values on the diagonal and 0 everywhere else. NumPy returns only the values.
* $V^T$ has a column for each word. The $T$ means that rows and columns are swapped, so $V$ has a row for each word.

The first column of $U$, the first singular value and the first row of $V^T$ belong to the first pattern, the second ones to the second pattern, and so on.

NumPy calculates all three:

<Run>

```python
U, S, Vt = np.linalg.svd(matrix, full_matrices=False)
print('U: ', U.shape)
print('S: ', S.shape)
print('Vt:', Vt.shape)
print('same matrix:', np.allclose(U * S @ Vt, matrix, atol=1e-5))
print('S:', ' '.join(f'{value:.2f}' for value in S))
```

```text
U:  (12, 8)
S:  (8,)
Vt: (8, 8)
same matrix: True
S: 4.57 3.46 2.45 2.00 1.07 0.00 0.00 0.00
```

</Run>

* `full_matrices=False` leaves out columns that would not be used. `U * S` multiplies each column of `U` by its singular value.
* `np.allclose()` checks that the product is the original matrix, except for tiny rounding errors.
* The last three singular values are 0, so these patterns explain nothing. The fifth is the smallest of the others, and only separates documents with a color from those without. Without these four patterns, four numbers per document are left.

The function `lsa()` keeps only the `k` strongest patterns:

```python showLineNumbers
def lsa(matrix: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    U, S, Vt = np.linalg.svd(matrix, full_matrices=False)
    return U[:, :k] * S[:k], Vt[:k].T * S[:k]
```

* L1: `matrix` is the document-term matrix, and `k` is the number of columns to keep. The function returns two matrices, one with a vector for each document and one with a vector for each word.
* L3: The patterns are sorted from the strongest to the weakest, so `U[:, :k]` keeps the first `k` columns of `U`, and `Vt[:k]` the first `k` rows of `Vt`. `.T` swaps the rows and columns, so that each word gets a row. Both matrices are multiplied by the singular values, so that a stronger pattern has larger numbers.

## Interpretable Vectors

Let us print the vectors of the documents:

<Run>

```python
document_vectors, word_vectors = lsa(matrix, 4)
for words, vector in zip(documents, document_vectors): print(f"{' '.join(words):>20}", *[f'{value + 0:>5.1f}' for value in vector.round(1)])
```

```text
love white cat meows  -1.4  -1.0   0.7   0.7
love black cat meows  -1.4  -1.0   0.7  -0.7
      love cat meows  -1.1  -1.0   0.7   0.0
hate white cat meows  -1.4  -1.0  -0.7   0.7
hate black cat meows  -1.4  -1.0  -0.7  -0.7
      hate cat meows  -1.1  -1.0  -0.7   0.0
love white dog barks  -1.4   1.0   0.7   0.7
love black dog barks  -1.4   1.0   0.7  -0.7
      love dog barks  -1.1   1.0   0.7   0.0
hate white dog barks  -1.4   1.0  -0.7   0.7
hate black dog barks  -1.4   1.0  -0.7  -0.7
      hate dog barks  -1.1   1.0  -0.7   0.0
```

</Run>

In the code, `round(1)` can give -0.0 for a tiny negative number, and adding 0 turns it into 0.0.

Nobody told LSA about animals, feelings or colors, but we can read them in the columns:

* **Column 1** has the same sign for all documents, so it does not separate them into groups. It mostly shows their number of words: -1.4 for four words, and -1.1 for three.
* **Column 2** is the animal: -1.0 for cats, and 1.0 for dogs.
* **Column 3** is the feeling: 0.7 for "_love_", and -0.7 for "_hate_".
* **Column 4** is the color: 0.7 for "_white_", -0.7 for "_black_", and 0.0 without a color.

The words get vectors with the same four columns:

<Run>

```python
for word, vector in zip(vocab, word_vectors): print(f'{word:>5}', *[f'{value + 0:>5.1f}' for value in vector.round(1)])
```

```text
barks  -1.7   1.7   0.0   0.0
black  -1.2   0.0   0.0  -1.4
  cat  -1.7  -1.7   0.0   0.0
  dog  -1.7   1.7   0.0   0.0
 hate  -1.7   0.0  -1.7   0.0
 love  -1.7   0.0   1.7   0.0
meows  -1.7  -1.7   0.0   0.0
white  -1.2   0.0   0.0   1.4
```

</Run>

* "_cat_" and "_meows_" have the same vector, because they always appear together.
* "_love_" and "_hate_" differ only in the column of the feeling, and "_white_" and "_black_" only in the column of the color.

:::tip
The signs of a column may be reversed on your computer, with cats at 1.0 and dogs at -1.0. Both are correct, because only the difference between the two sides has a meaning.
:::

An **embedding** is a short vector that represents a word or a text, with numbers learned from data so that similar words or texts get similar vectors. The vectors of LSA are embeddings, while a bag of words is not: it has a position for every word of the vocabulary, and its numbers are only counts. In our example, we can still say what each number of an embedding stands for, which makes these embeddings **interpretable**.

<Quiz hw="hw5" id="Q3">

**Q3** (0.2 pts): In our example, we can name what each column stands for. Would you expect this if you ran LSA on thousands of news articles, and why or why not?

</Quiz>

## Word Embeddings from Books

The same functions work for real text. The documents are now the paragraphs of the first six Oz books:

<Run>

```python
from src.ngram_models import BOOKS, read_paragraphs

paragraphs = [[word.lower() for word in words] for words in read_paragraphs(BOOKS[:6])]
vocab = vocabulary(paragraphs, 5)
matrix = document_term_matrix(paragraphs, vocab)
nonzero = np.count_nonzero(matrix)
print('shape: ', matrix.shape)
print(f'dense:  {matrix.size:>10,} numbers')
print(f'sparse: {nonzero:>10,} numbers ({nonzero / matrix.size:.2%})')
```

```text
shape:  (8499, 3606)
dense:  30,647,394 numbers
sparse:    228,172 numbers (0.74%)
```

</Run>

* `matrix.size` is the number of all cells, and `np.count_nonzero()` counts those that are not 0. The Counters of `bag_of_words()` store only these, together with their positions.
* In dense notation, more than 99% of the memory is spent on zeros, and a program also spends time on multiplying and adding them.

For six books, this is no problem: the matrix takes 123 MB. But the waste grows with the collection. With a million documents and a million words, the matrix would have a trillion numbers in dense notation, about 4,000 GB. In sparse notation, its size depends only on how many different words each document really has. Programs that work with such vectors, such as search engines, therefore store them in sparse notation.

LSA turns each word into 50 numbers, almost none of which is 0. Such short vectors are called **dense vectors**, and NumPy compares all of them at once. The function `most_similar()` does the same as [`nearest()`](distributional-hypothesis#cosine-similarity), but for the rows of a dense matrix:

```python showLineNumbers
def most_similar(vectors: np.ndarray, vocab: dict[str, int], target: np.ndarray, n: int) -> list[tuple[str, float]]:
    similarities = vectors @ target / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(target))
    words = list(vocab)
    return [(words[i], similarities[i]) for i in np.argsort(-similarities)[:n]]
```

* L1: `vectors` has the vector of each word of `vocab` in its rows, `target` is the vector to compare them with, and `n` is the number of words to find. The function returns the words with their similarities, the most similar one first.
* L2: This is the formula of the cosine similarity for all rows at once. `vectors @ target` gives the dot product of each row with the target, `np.linalg.norm()` calculates the length of a vector, and `axis=1` that of each row.
* L4: `np.argsort()` returns the positions of the numbers from the smallest to the largest. The minus sign reverses this order.

Let us reduce the matrix to 50 columns, and find the nearest neighbors of five words:

<Run>

```python
_, word_vectors = lsa(matrix, 50)
for word in ['road', 'river', 'happy', 'witch', 'king']:
    found = most_similar(word_vectors, vocab, word_vectors[vocab[word]], 5)[1:]
    print(f'{word:>5}:', '  '.join(f'{other:<11}  {similarity:.2f}' for other, similarity in found))
```

```text
 road: along        0.80  started      0.77  until        0.77  farther      0.76
river: until        0.69  mountain     0.68  the          0.68  road         0.67
happy: contented    0.78  kindness     0.73  people       0.71  free         0.71
witch: wicked       0.89  shoes        0.76  wished       0.70  herself      0.70
 king: nome         0.96  roquat       0.89  general      0.85  underground  0.82
```

</Run>

* This run takes about 5 seconds, because NumPy calculates all 3,606 patterns, although we keep only 50.
* "_river_" is no longer close to "_kitten_", but to "_mountain_" and "_road_", although "_until_" and "_the_" are still among its neighbors.
* Many neighbors come from the stories. The witch in the books is wicked and wants Dorothy's shoes, and the king of the Nomes is called Roquat and lives underground.

LSA finds its vectors in one calculation on the whole table. To learn from more text, the table has to grow, and usually the whole calculation is repeated. [Neural Networks](neural-networks) introduces another way to find good numbers: start with random ones, and improve them step by step.

## References

1. Source: [src/latent_semantic_analysis.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/latent_semantic_analysis.py).
2. [Indexing by Latent Semantic Analysis](https://doi.org/10.1002/(SICI)1097-4571(199009)41:6%3C391::AID-ASI1%3E3.0.CO;2-9), Deerwester et al., Journal of the American Society for Information Science, 41(6), 1990.
3. [numpy.linalg.svd()](https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html), NumPy documentation.
4. [NumPy: the absolute basics for beginners](https://numpy.org/doc/stable/user/absolute_beginners.html), NumPy documentation.
