---
title: Neural Networks
status: done
---

# Neural Networks

import NetworkSteps from '@site/src/components/NetworkSteps';
import TrainingSteps from '@site/src/components/TrainingSteps';

A **neural network** turns a vector into a prediction by multiplying it with matrices of numbers, called **weights**. Nobody sets these weights by hand. They start with arbitrary values, and are improved step by step until the predictions fit a set of examples. LLMs are neural networks, and they are trained in the same way, with billions of weights.

## Softmax Regression

Our first task is to decide whether a sentence is positive or negative. The smallest network for this has one matrix of weights $W$, with a row for each word and a column for each answer, called a **class**. A sentence is given as its row $x$ of the [document-term matrix](latent-semantic-analysis#document-term-matrix), and $xW$ adds up the weights of its words, which gives one score per class. A higher score means that the class fits better.

Scores can be any numbers, so the **softmax** function turns them into probabilities:

$$
P(k \mid x) = \frac{e^{s_k}}{\sum_j e^{s_j}} \qquad \text{where } s = xW
$$

The exponential function $e^s$ makes every score greater than 0, and the division makes the probabilities add up to 1. This model is called **softmax regression**.

```python showLineNumbers
import numpy as np

def softmax(scores: np.ndarray) -> np.ndarray:
    exp = np.exp(scores - scores.max(axis=1, keepdims=True))
    return exp / exp.sum(axis=1, keepdims=True)
```

* L3: `scores` has a row for each sentence and a column for each class. The function returns a matrix of the same shape, with probabilities.
* L4: Subtracting the largest score of each row does not change the result, but it keeps the numbers from becoming too large for the computer. `keepdims=True` keeps the result as a column, so that NumPy subtracts it from [each column of the matrix](https://numpy.org/doc/stable/user/basics.broadcasting.html).

Let us set the weights for two sentences by hand, to see what they do. "_love_" gets a weight of 1.5 for positive, and "_hate_" a weight of 1.5 for negative:

<Run>

```python
from src.distributional_hypothesis import vocabulary
from src.latent_semantic_analysis import document_term_matrix

sentences = ['i love it', 'i hate it']
documents = [sentence.split() for sentence in sentences]
vocab = vocabulary(documents, 1)
X = document_term_matrix(documents, vocab)
W = np.array([[0, 1.5], [0, 0], [0, 0], [1.5, 0]])
print('words: ', list(vocab))
print('scores:', (X @ W).tolist())
print('probs: ', softmax(X @ W).round(2).tolist())
```

```text
words:  ['hate', 'i', 'it', 'love']
scores: [[1.5, 0.0], [0.0, 1.5]]
probs:  [[0.82, 0.18], [0.18, 0.82]]
```

</Run>

* Each pair of numbers belongs to one sentence: first the value for positive, then the value for negative.
* The first sentence is positive with a probability of 0.82, and the second is negative with the same probability. The words "_i_" and "_it_" have weights of 0, so they change nothing.

The figure draws this model as a network, with the numbers of "_i love it_". The numbers of $x$ are the **input layer**, and the scores are the **output layer**. Every input is connected to every output, and each connection has one of the weights in $W$:

![A network with the inputs hate, i, it and love on the left and the outputs positive and negative on the right. Thick lines with a weight of 1.5 connect love to positive and hate to negative, and all other connections are thin. The scores 1.5 and 0 become the probabilities 0.82 and 0.18](/img/distributional_semantics/softmax-regression.svg)

The two thick lines have a weight of 1.5, and the thin ones a weight of 0. An output adds up its inputs, each multiplied by the weight of its connection. The input of "_love_" is 1, so its weight counts for positive. The input of "_hate_" is 0, so its weight has no effect here.

## Training

Good weights were easy to guess for two sentences, but not for the vocabulary of a language. **Training** finds them from examples whose answers are known. It needs two things: a number that says how wrong the predictions are, and a way to make this number smaller.

The number is the **loss**. It is the negative logarithm of the probability that the model gives to the right answer, averaged over all examples, as for an [LLM](../language_models/language-models-in-llms#training-loss):

```python showLineNumbers
def loss(probs: np.ndarray, Y: np.ndarray) -> float:
    return -np.log((probs * Y).sum(axis=1)).mean()
```

* L1: `probs` is the result of `softmax()`, and `Y` has the right answers in the same shape, with a 1 for the right class of each sentence and a 0 for the other. The function returns the average loss.
* L2: Multiplying by `Y` leaves only the probability of the right class.

**Gradient descent** makes the loss smaller. The **gradient** says for every weight how the loss changes if this weight grows a little. If the loss would increase, the weight is reduced, and if the loss would decrease, it is increased. How far the weights move in each step is set by the **learning rate** $\eta$:

$$
W \leftarrow W - \eta \cdot \frac{1}{n} X^T (P - Y)
$$

For softmax regression, the gradient is simple. $P - Y$ is the error, the difference between the predicted probabilities $P$ and the right answers $Y$. Multiplying it by $X^T$ gives the error of each sentence to the words that appear in it, and dividing by the number of sentences $n$ takes the average.

```python showLineNumbers
RATE = 0.5

def train_softmax(X: np.ndarray, Y: np.ndarray, steps: int) -> np.ndarray:
    W = np.zeros((X.shape[1], Y.shape[1]))
    for _ in range(steps):
        error = softmax(X @ W) - Y
        W -= RATE * X.T @ error / len(X)
    return W
```

* L1: The learning rate. If it is too small, training takes long. If it is too large, the weights jump past good values.
* L3: `X` has the sentences, `Y` the right answers, and `steps` is how often the weights are changed. The function returns the weights.
* L4: Start with weights of 0, so that both classes have the same probability.
* L6-7: Calculate the error of all sentences, and change all weights at once.

We train on the same two sentences, and look at the weights after different numbers of steps:

<Run>

```python
Y = np.array([[1, 0], [0, 1]])
print(f"{'step':>4} {'loss':>6} {'P(positive | i love it)':>24} {'weight of love':>15}")
for steps in [0, 1, 10, 200]:
    W = train_softmax(X, Y, steps)
    probs = softmax(X @ W)
    print(f"{steps:>4} {loss(probs, Y):>6.3f} {probs[0, 0]:>24.2f} {W[vocab['love'], 0]:>15.2f}")
```

```text
step   loss  P(positive | i love it)  weight of love
   0  0.693                     0.50            0.00
   1  0.576                     0.56            0.12
  10  0.192                     0.83            0.78
 200  0.010                     0.99            2.29
```

</Run>

* The first row of `Y` says that "_i love it_" is positive, and the second that "_i hate it_" is negative. The last column is the weight of "_love_" for positive.
* The first step can be checked by hand. The probability of positive for "_i love it_" is 0.5, but should be 1, so the error is -0.5. The word "_love_" appears only in this sentence, so its weight changes by $-0.5 \cdot \frac{-0.5}{2} = 0.125$, which the table shows as 0.12.
* At the beginning, the model guesses, and its loss is $-\log 0.5 = 0.693$. Training finds by itself that "_love_" speaks for positive.

The animation shows the weights of all four words for the positive class. The curve shows the loss for each weight of "_love_", if the other weights change along with it. Gradient descent moves the weight downhill on this curve. Use the buttons to go through the training:

<TrainingSteps />

After the first step, "_love_" and "_hate_" already have the right signs. The later steps make them larger, but by less and less: as the predictions improve, the error shrinks, and the curve gets flatter.

<Quiz hw="hw5" id="Q4">

**Q4** (0.2 pts): The weight of "it" stays 0 in our example. What kind of training sentences would give it a positive weight for the positive class, and why would this be a problem?

</Quiz>

## Hidden Layer

Softmax regression adds up one weight per word, so each word always pushes the prediction in the same direction. Let us add two sentences in which "_not_" reverses the meaning:

| Sentence | Class |
|---|---|
| i love it | positive |
| i hate it | negative |
| i do not love it | negative |
| i do not hate it | positive |

No weights can get all four right. Adding "_do not_" changes the scores of both sentences by the same amounts, so it cannot push one toward negative and the other toward positive. In the figure, each sentence is a point, and softmax regression can only separate the classes with a single straight line:

![Four sentences as the corners of a square, with equal classes in opposite corners. One line cannot separate the classes, but two lines can](/img/distributional_semantics/hidden-layer.svg)

A network with a **hidden layer** can do more. It first calculates several new numbers from the input, called **hidden units**, and then predicts the class from them. Each hidden unit can draw a line of its own, and the last step combines them:

$$
h = \mathrm{relu}(xA) \qquad P = \mathrm{softmax}(hB)
$$

$A$ and $B$ are two matrices of weights. Between them, the **activation function** relu replaces every negative number with 0. It is needed because two multiplications in a row are the same as one with the matrix $AB$, so without it, the network could not separate more than softmax regression.

```python showLineNumbers
def relu(values: np.ndarray) -> np.ndarray:
    return np.maximum(values, 0)
```

* L1: `values` is a matrix, and the function returns it without its negative numbers.

To train both matrices, the numbers first go forward from the words to the classes. The error is known only there, so it has to be passed back to $A$ through $B$. This is called **backpropagation**. The animation shows it for "_i do not love it_", in a network with 3 hidden units that starts with random weights:

<NetworkSteps />

The function `train_network()` does the same for all sentences at once:

```python showLineNumbers
def train_network(X: np.ndarray, Y: np.ndarray, size: int, steps: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(X.shape[1], size))
    B = rng.normal(size=(size, Y.shape[1]))
    for _ in range(steps):
        H = relu(X @ A)
        error = softmax(H @ B) - Y
        gradient_B = H.T @ error / len(X)
        gradient_A = X.T @ (error @ B.T * (H > 0)) / len(X)
        A -= RATE * gradient_A
        B -= RATE * gradient_B
    return A, B
```

* L1: `size` is the number of hidden units, and `seed` makes the random numbers repeatable. The other parameters are those of `train_softmax()`. The function returns both matrices.
* L2-4: Start with random weights. If they were all equal, all hidden units would stay equal too, and work like a single one.
* L6-7: Calculate the hidden units `H`, the probabilities and the error.
* L8: The same gradient as before, with `H` in place of `X`.
* L9: `error @ B.T` gives each hidden unit its share of the error. `H > 0` is 0 where relu has removed a number, because a small change of the weights has no effect there.

We train both models on the four sentences:

<Run>

```python
sentences = ['i love it', 'i hate it', 'i do not love it', 'i do not hate it']
documents = [sentence.split() for sentence in sentences]
X = document_term_matrix(documents, vocabulary(documents, 1))
Y = np.array([[1, 0], [0, 1], [0, 1], [1, 0]])
regression = softmax(X @ train_softmax(X, Y, 2000))
A, B = train_network(X, Y, 8, 1000, 0)
network = softmax(relu(X @ A) @ B)
print(f"{'P(positive)':<16} {'softmax regression':>18} {'hidden layer':>13}")
for sentence, a, b in zip(sentences, regression, network): print(f'{sentence:<16} {a[0]:>18.2f} {b[0]:>13.2f}')
```

```text
P(positive)      softmax regression  hidden layer
i love it                      0.50          1.00
i hate it                      0.50          0.00
i do not love it               0.50          0.00
i do not hate it               0.50          1.00
```

</Run>

Even after 2,000 steps, softmax regression can only guess. The network with 8 hidden units gets all four sentences right. This is not guaranteed, because the result depends on the random numbers at the start.

The price is that the model becomes harder to understand. In softmax regression, the weight of "_love_" can be read directly. In a hidden layer, the effect of a word is spread over many units, and depends on the other words. A network with several hidden layers is known as **deep learning**. The LLM [GPT-3](https://arxiv.org/abs/2005.14165), for example, has 96 layers.

Training on examples with right answers from people, as we did here, is called **supervised learning**. It works well, but somebody has to label every example, and most text has no labels. **Unsupervised learning** needs no right answers at all: [LSA](latent-semantic-analysis), for example, only looks for patterns in the counts. A neural network, as we train it here, does need right answers, but it can also take them from plain text, if it predicts something that the text already shows. A language model predicts the next word, and [Word2Vec](word2vec) predicts the words nearby.

<Quiz hw="hw5" id="Q5">

**Q5** (0.3 pts): Softmax regression could learn our four sentences if we added "not love" and "not hate" to the vocabulary, as if each were a single word. Why is this not a good solution for real text, and what does a hidden layer do better?

</Quiz>

## References

1. Source: [src/neural_networks.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/neural_networks.py).
2. [Learning Representations by Back-propagating Errors](https://doi.org/10.1038/323533a0), Rumelhart et al., Nature, 323, 1986.
3. [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165) (GPT-3), Brown et al., NeurIPS, 2020.
4. [Broadcasting](https://numpy.org/doc/stable/user/basics.broadcasting.html), NumPy documentation.
