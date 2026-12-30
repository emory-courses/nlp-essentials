---
title: Distributional Semantics in LLMs
status: done
---

# Distributional Semantics in LLMs

import ClusterSteps from '@site/src/components/ClusterSteps';

The first thing that an LLM does with a token is to replace it with its embedding, a vector learned in training like those of [Word2Vec](word2vec). Related models go further, and give a whole text a single vector. Everything that we have done with the vectors of words then works for sentences and documents too: we can compare them, classify them, and find groups among them.

## Text Embeddings

An **embedding model** is a neural network that turns a text into one vector, so that texts with similar meanings get similar vectors. OpenAI built its [early embedding models](https://arxiv.org/abs/2201.10005) from GPT models, and trained them to give similar vectors to pieces of text that are neighbors on the internet. This is the [distributional hypothesis](distributional-hypothesis) again, for whole texts instead of words.

The function `embed()` uses text-embedding-3-small, a small model of OpenAI, with the `client` from [LLM API](../large_language_models/llm-api#first-request):

```python showLineNumbers
import numpy as np
from openai import OpenAI

def embed(client: OpenAI, texts: list[str]) -> np.ndarray:
    vectors = []
    for i in range(0, len(texts), 2000):
        response = client.embeddings.create(model='text-embedding-3-small', input=texts[i:i + 2000])
        vectors += [item.embedding for item in response.data]
    return np.array(vectors)
```

* L4: `texts` are the texts to embed, which can be single words. The function returns a matrix with one row per text.
* L6: Send 2,000 texts at a time, because a request can have [at most 2,048](https://developers.openai.com/api/reference/resources/embeddings/methods/create).

The word "_bat_" can be an animal or a piece of sports equipment. Let us compare two sentences with the words "_bird_" and "_baseball_":

<Run>

```python
sentences = ['A bat flew out of the cave.', 'He swung the bat and missed the ball.']
bird, baseball, *vectors = embed(client, ['bird', 'baseball', *sentences])
print('numbers per text:', len(bird))
print(f"{'':<37}  {'bird':>4}  {'baseball':>8}")
for sentence, vector in zip(sentences, vectors): print(f'{sentence:<37}  {vector @ bird:.2f}  {vector @ baseball:>8.2f}')
```

```text
numbers per text: 1536
                                       bird  baseball
A bat flew out of the cave.            0.33      0.24
He swung the bat and missed the ball.  0.18      0.34
```

</Run>

* `embed()` returns one vector for each text, which represents the whole text, whether it is a single word such as "_bird_" or a sentence.
* In `[..., *sentences]`, the `*` puts the items of `sentences` into the new list one by one. On the left side of `=`, it does [the opposite](https://docs.python.org/3/reference/simple_stmts.html#assignment-statements): `bird` and `baseball` get the first two vectors, and `*vectors` collects the rest in a list.
* These embeddings have a length of 1, so the dot product `@` is already the cosine similarity.
* The first sentence is closer to "_bird_", and the second to "_baseball_", although both have the word "_bat_". The model takes the whole sentence into account.

[Vector arithmetic](word2vec#vector-arithmetic) works with these vectors as well. We train the embeddings of [Word2Vec](word2vec#skip-gram) again, and give the same three calculations to both:

<Run>

```python
from src.distributional_hypothesis import context_vectors, vocabulary
from src.latent_semantic_analysis import to_matrix
from src.ngram_models import BOOKS, read_paragraphs
from src.word2vec import analogy, skip_gram

paragraphs = [[word.lower() for word in words] for words in read_paragraphs(BOOKS[:6])]
vocab = vocabulary(paragraphs, 5)
counts = to_matrix(context_vectors(paragraphs, vocab, 4), len(vocab))
word2vec, _ = skip_gram(np.eye(len(vocab), dtype=np.float32), counts, 50, 200, 2)
embeddings = embed(client, list(vocab))
print(f"{'':>19}  {'Word2Vec':<8}  embedding model")
for a, b, c in [('uncle', 'man', 'woman'), ('boy', 'he', 'she'), ('king', 'man', 'woman')]:
    by_word2vec = analogy(word2vec, vocab, a, b, c)
    by_model = analogy(embeddings, vocab, a, b, c)
    print(f"{f'{a} - {b} + {c}':>19}  {by_word2vec[0]:<8}  {'  '.join(by_model[:3])}")
```

```text
                     Word2Vec  embedding model
uncle - man + woman  aunt      aunt  niece  grandmother
     boy - he + she  girl      boys  girl  girls
 king - man + woman  witch     queen  leader  chief
```

</Run>

* The embedding model has learned from far more text than six books, so it finds "_queen_", where our Word2Vec finds "_witch_".
* It is not better everywhere: for "_boy_", the plural "_boys_" comes before "_girl_".

:::tip
Embedding all 3,606 words of the vocabulary costs about \$0.0001, because they are only 6,034 tokens, and the model costs \$0.02 per million (December 2026). Once you have saved the embeddings, you can use them for many purposes without paying again.
:::

## Semantic Similarity

How similar two texts are in meaning is called their **semantic similarity**. With word embeddings, the simplest vector for a sentence is the average of the vectors of its words. The function `average()` calculates it, with the words that `to_words()` finds in the sentence:

```python showLineNumbers
from src.pattern_based_tokenization import tokenize_pattern

def to_words(text: str) -> list[str]:
    return [word.lower() for word in tokenize_pattern(text)]

def average(vectors: np.ndarray, vocab: dict[str, int], text: str) -> np.ndarray:
    mean = np.mean([vectors[vocab[word]] for word in to_words(text) if word in vocab], axis=0)
    return mean / np.linalg.norm(mean)
```

* L3: `text` is a sentence. The function returns its words and punctuation marks in lowercase.
* L6: `vectors` has the embedding of each word of `vocab`. The function returns one vector for the whole text.
* L7: Words that are not in the vocabulary are left out.
* L8: Divide the vector by its length, so that it has a length of 1, like the vectors of the embedding model.

The function `compare()` prints how similar a sentence is to several others, for this average and for the embedding model:

```python showLineNumbers
def compare(text: str, others: list[str]):
    vector, *vectors = embed(client, [text, *others])
    print(f'{text:<32}  average  embedding model')
    for other, v in zip(others, vectors):
        print(f'  {other:<30}  {average(word2vec, vocab, text) @ average(word2vec, vocab, other):>7.2f}  {vector @ v:>15.2f}')
    print()
```

* L1: `text` is compared with each sentence in `others`. The function prints one row for each of them, and returns nothing.
* L5: The first number compares the averages, made from our Word2Vec, and the second the vectors of the embedding model.

We use it for two sentences:

<Run>

```python
compare('The dog chased the cat.', ['A puppy ran after a kitten.', 'The king sat on his throne.', 'The cat chased the dog.', 'The cat was chased by the dog.'])
compare('I love it.', ['It is wonderful.', 'I hate it.'])
```

```text
The dog chased the cat.           average  embedding model
  A puppy ran after a kitten.        0.84             0.71
  The king sat on his throne.        0.74             0.09
  The cat chased the dog.            1.00             0.95
  The cat was chased by the dog.     0.96             0.87

I love it.                        average  embedding model
  It is wonderful.                   0.84             0.54
  I hate it.                         0.84             0.55

```

</Run>

* "_A puppy ran after a kitten_" has no word in common with "_The dog chased the cat_", but both methods find them similar. A bag of words would only see that they share a period. Our vocabulary does not have "_chased_" and "_puppy_", so the average leaves them out.
* For the average, the sentence about a king is almost as similar as the one about a puppy (0.74 and 0.84). For the embedding model, the two are far apart (0.09 and 0.71), so it separates related from unrelated sentences much more clearly.
* The average ignores the order of the words, so it cannot tell who chased whom. The embedding model gives the two sentences different vectors, but it is not reliable either: the opposite sentence gets 0.95, and "_The cat was chased by the dog_", which has the same meaning, only 0.87.
* Only compare numbers within a column. That 0.71 is lower than 0.84 does not make the embedding model worse.

:::info
Semantic similarity is also used to search. In **semantic search**, a program embeds a question, and finds the texts with the most similar vectors. If an LLM then writes the answer from these texts, this is called [**retrieval-augmented generation**](https://arxiv.org/abs/2005.11401) (RAG).
:::

<Quiz hw="hw5" id="Q10">

**Q10** (0.2 pts): For the embedding model, "I love it" is about as similar to "I hate it" as to "It is wonderful". Why does this happen, and why can softmax regression still learn to tell praise from complaints from these embeddings?

</Quiz>

## Classification

In [Neural Networks](neural-networks#training), softmax regression learned from bags of words whether a sentence is positive or negative. Its input can be any matrix with one row per sentence, so embeddings work without changing the function. We train it on eight sentences about movies, and test it on ten others. All of them were made up for this page:

<Run>

```python
from src.latent_semantic_analysis import document_term_matrix
from src.neural_networks import softmax, train_softmax

positive = ['I love this movie.', 'What a wonderful story.', 'The acting was excellent.', 'I enjoyed every minute.']
negative = ['I hate this movie.', 'What a terrible story.', 'The acting was awful.', 'I regret every minute.']
training = positive + negative
Y = np.array([[1, 0]] * 4 + [[0, 1]] * 4)
reviews = [
    'It moved me to tears.', 'My kids laughed the whole time.', 'A masterpiece from beginning to end.', 'Me encantó la película.',
    'It was a waste of money.', 'I fell asleep after ten minutes.', 'The plot makes no sense.', 'Qué aburrimiento.',
    'I did not love it.', 'I did not hate it.'
]
review_vocab = vocabulary([to_words(text) for text in training], 1)
bags, new_bags = [document_term_matrix([to_words(text) for text in texts], review_vocab) for texts in (training, reviews)]
X, new_X = embed(client, training), embed(client, reviews)
by_words = softmax(new_bags @ train_softmax(bags, Y, 1000))
by_model = softmax(new_X @ train_softmax(X, Y, 1000))
print(f"{'P(positive)':<36}  bag of words  embedding model")
for text, a, b in zip(reviews, by_words, by_model): print(f'{text:<36}  {a[0]:>12.2f}  {b[0]:>15.2f}')
```

```text
P(positive)                           bag of words  embedding model
It moved me to tears.                         0.50             0.82
My kids laughed the whole time.               0.50             0.87
A masterpiece from beginning to end.          0.50             0.95
Me encantó la película.                       0.50             0.98
It was a waste of money.                      0.50             0.04
I fell asleep after ten minutes.              0.50             0.24
The plot makes no sense.                      0.50             0.05
Qué aburrimiento.                             0.50             0.08
I did not love it.                            0.99             0.22
I did not hate it.                            0.01             0.39
```

</Run>

* Each row of `Y` is the class of a training sentence: `[1, 0]` for positive, and `[0, 1]` for negative. The first number of a result, such as `a[0]`, is therefore the probability of positive.
* The first four sentences are positive, and the next four negative. With bags of words, the model can only guess, because the training sentences have none of their words that matter. With embeddings, it gets all eight right.
* "_Me encantó la película_" ("I loved the movie") and "_Qué aburrimiento_" ("How boring") are Spanish, but all training sentences are English. The embeddings of both languages are similar enough for the same weights to work.
* The last two sentences have "_not_". Bags of words get both wrong. With embeddings, the first is right, but "_I did not hate it_" is still taken for negative.

In 100 trainings, each with a different choice of eight sentences from a list of 20, the model with embeddings got at least eight of the ten right each time. "_I did not hate it_" was wrong in 94 of them. Embeddings do not solve every problem, but they let a small model learn from very few examples, because the embedding model has already learned from a large amount of text which sentences are alike. Using what a model has learned from one task for another is called **transfer learning**.

An LLM could also classify the sentences from a prompt, without any training. Embeddings are an alternative when there are many texts: each one is embedded once, and the same vectors can be used for many tasks.

<Quiz hw="hw5" id="Q11">

**Q11** (0.2 pts): A company has trained a classifier on the embeddings of one model, and wants to switch to a better embedding model. Can it keep the weights of its classifier? Why or why not?

</Quiz>

## Clustering

Classification needs examples with labels. **Clustering** needs none: it divides vectors into groups, called **clusters**, so that similar ones are together. A simple method is **k-means**. It starts with $k$ random vectors as the centers of the groups, and repeats two steps: put every vector into the group with the most similar center, and move each center to the average of its group.

The animation shows both steps for 18 words. Their embeddings are reduced to two numbers with [SVD](latent-semantic-analysis), so that we can draw each word as a point. Go through the rounds with the first start, and then with the second:

<ClusterSteps />

With the first start, some colors first join the feelings and others the animals, but the centers move until the colors, the animals and the feelings are apart. With the second start, two of the centers are colors. They divide the colors between them, and the animals and the feelings have to share the third.

The function `kmeans()` does the same with all numbers of the embeddings. The closest center is then the one with the highest cosine similarity:

```python showLineNumbers
def kmeans(vectors: np.ndarray, k: int, rounds: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    centers = vectors[rng.choice(len(vectors), k, replace=False)]
    for _ in range(rounds):
        groups = (vectors @ centers.T).argmax(axis=1)
        for i in range(k):
            if (groups == i).any(): centers[i] = vectors[groups == i].mean(axis=0)
        centers /= np.linalg.norm(centers, axis=1, keepdims=True)
    return groups, centers
```

* L1: `vectors` has one embedding of length 1 per row, `k` is the number of groups, `rounds` is how often both steps are repeated, and `seed` makes the random choice repeatable. The function returns the group of each vector, as a number from 0 to `k - 1`, and the center of each group.
* L3: Choose `k` different vectors as the first centers.
* L4: The animation stops when no word changes its group. To keep the code simple, the function always runs all `rounds`.
* L5: The first step: the similarity of every vector with every center. `argmax(axis=1)` returns the position of the highest one in each row.
* L6-7: The second step: move each center to the average of its group. A center whose group has become empty stays where it is, because there is nothing to average.
* L8: Divide the centers by their lengths, so that the dot product stays the cosine similarity.

We divide the words that appear at least 20 times in the six Oz books into 30 groups. The run uses two seeds, and prints the groups of three words, beginning with the words closest to the center:

<Run>

```python
vocab = vocabulary(paragraphs, 20)
words, vectors = list(vocab), embed(client, list(vocab))
print(f'words: {len(words):,}')
for seed in [0, 3]:
    groups, centers = kmeans(vectors, 30, 20, seed)
    print(f'\nseed {seed}:')
    for word in ['green', 'afraid', 'witch']:
        i = groups[vocab[word]]
        members = [words[j] for j in np.argsort(-vectors @ centers[i]) if groups[j] == i]
        print(f"  {word:>6}: {len(members):>2} words  {'  '.join(members[:7])}")
```

```text
words: 1,331

seed 0:
   green: 43 words  blue  red  white  gray  brown  purple  golden
  afraid: 42 words  afraid  bad  unhappy  frightened  dreadful  feared  awful
   witch: 32 words  adventurers  servants  beasts  creatures  enemies  travelers  enemy

seed 3:
   green: 25 words  blue  purple  pink  red  bright  color  white
  afraid: 17 words  fear  afraid  courage  brave  feared  dare  worry
   witch: 16 words  sorceress  sorcerer  fairy  magic  wizard  magical  witch
```

</Run>

* Nobody told the program about colors or feelings, but in both runs, it finds a group for each.
* With seed 0, "_witch_" is among people and creatures, and with seed 3 among words about magic. The result depends on the random start, and on the number of groups that we choose.
* The API can return slightly different numbers for the same text, so a few words may change their group when you run this again, even with the same seed.

The same function works for longer texts, such as the reviews of a product or the answers to a survey. A common use is to find out what a large collection is about before reading it. An LLM can then read a few texts of each group, and suggest a name for it.

The embedding model understood which "_bat_" was meant, while Word2Vec has only one vector for this word. To do this, a network has to change the vector of a word depending on the words around it. [Sequence Modeling](/chapters/contextual_encoding/overview) shows how.

<Quiz hw="hw5" id="Q12">

**Q12** (0.2 pts): A company groups its customer complaints with k-means, and two runs with different seeds give different groups. How would you decide which grouping to use, and why can you not simply measure which one is correct?

</Quiz>

## References

1. Source: [src/distributional_semantics_in_llms.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/distributional_semantics_in_llms.py).
2. [Text and Code Embeddings by Contrastive Pre-Training](https://arxiv.org/abs/2201.10005), Neelakantan et al., arXiv, 2022.
3. [Vector embeddings](https://developers.openai.com/api/docs/guides/embeddings), OpenAI documentation.
4. [Create embeddings](https://developers.openai.com/api/reference/resources/embeddings/methods/create), OpenAI API reference.
5. [text-embedding-3-small](https://developers.openai.com/api/docs/models/text-embedding-3-small), OpenAI documentation.
6. [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401), Lewis et al., NeurIPS, 2020.
7. [Assignment statements](https://docs.python.org/3/reference/simple_stmts.html#assignment-statements), Python documentation.
