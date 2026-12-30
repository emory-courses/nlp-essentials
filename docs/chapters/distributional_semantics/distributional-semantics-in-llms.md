---
title: Distributional Semantics in LLMs
---

# Distributional Semantics in LLMs

The first thing that an LLM does with a token is to replace it with its embedding, a vector learned in training like those of [Word2Vec](word2vec). Embeddings are also useful outside an LLM, to find the texts that it needs to answer a question. An LLM knows only its training data and what is in the prompt, and a whole library does not fit into a prompt, or costs too much. This page builds a search over the Oz books, and lets GPT-6 Luna answer from the results.

## Keyword Search

A search returns short parts of a text, called **passages**, so that the LLM does not have to read whole books. The function `read_passages()` splits the books:

```python showLineNumbers
from pathlib import Path

def read_passages(paths: list[Path], size: int) -> list[str]:
    passages = []
    for path in paths:
        lines = []
        for line in path.read_text(encoding='utf-8').splitlines():
            if line.strip(): lines.append(line)
            if len(' '.join(lines).split()) >= size:
                passages.append('\n'.join(lines))
                lines = []
        if lines: passages.append('\n'.join(lines))
    return passages
```

* L3: `paths` are the files to read, and `size` is the smallest number of words in a passage. The function returns the passages as strings.
* L8-11: Collect whole paragraphs until they have enough words, then start a new passage.
* L12: The rest of a book becomes a passage too, even if it is shorter.

A classic search compares the words of the question with those of each passage. Not all words are equally useful for this: almost every passage has "_the_", but only a few have "_melting_". The **inverse document frequency** (IDF) gives a word $w$ a weight that depends on the number of passages with this word, where $N$ is the number of all passages:

$$
\mathrm{IDF}(w) = \log \frac{N}{\text{number of passages with } w}
$$

```python showLineNumbers
import numpy as np

def idf(counts: np.ndarray) -> np.ndarray:
    return np.log(len(counts) / (counts > 0).sum(axis=0))
```

* L3: `counts` is a [document-term matrix](latent-semantic-analysis#document-term-matrix) with one row per passage. The function returns one weight for each word.
* L4: `counts > 0` marks the words that appear in each passage, and `sum(axis=0)` counts the passages for each word.

The helper `to_words()` splits a text into words in lowercase:

```python showLineNumbers
from src.pattern_based_tokenization import tokenize_pattern

def to_words(text: str) -> list[str]:
    return [word.lower() for word in tokenize_pattern(text)]
```

* L3: `text` is a passage or a question. The function returns its words and punctuation marks.

<Run>

```python
from src.distributional_hypothesis import vocabulary
from src.latent_semantic_analysis import document_term_matrix
from src.ngram_models import BOOKS

passages = read_passages(BOOKS[:6], 150)
documents = [to_words(passage) for passage in passages]
vocab = vocabulary(documents, 1)
counts = document_term_matrix(documents, vocab)
weights = idf(counts)
print(f'passages: {len(passages):,}, words in the vocabulary: {len(vocab):,}')
for word in ['the', 'what', 'witch', 'wet', 'melting']: print(f'{word:>7}  {weights[vocab[word]]:.2f}')
```

```text
passages: 1,439, words in the vocabulary: 9,447
    the  0.00
   what  1.00
  witch  2.60
    wet  4.56
melting  6.58
```

</Run>

The counts are in [dense notation](latent-semantic-analysis#document-term-matrix), so the same search will also work for embeddings. A real search engine keeps the counts sparse.

A count multiplied by the weight of its word is called **TF-IDF**, where TF stands for term frequency. The function `search()` finds the vectors that are most similar to the vector of a question:

```python showLineNumbers
def search(vectors: np.ndarray, query: np.ndarray, n: int) -> list[int]:
    similarities = vectors @ query / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(query))
    return np.argsort(-similarities)[:n].tolist()
```

* L1: `vectors` has one row per passage, `query` is the vector of the question, and `n` is the number of passages to find. The function returns their positions, the most similar one first.
* L2: The [cosine similarity](distributional-hypothesis#cosine-similarity) of each passage with the question, as in [`most_similar()`](latent-semantic-analysis#word-embeddings-from-books).

The next run searches with plain counts and with TF-IDF. For the best passage, it prints which words contribute most to the dot product with the question:

<Run>

```python
keywords = counts * weights
words = list(vocab)
for question in ['Who gave the Scarecrow his brains?', 'What happens when the Wicked Witch gets wet?']:
    query = document_term_matrix([to_words(question)], vocab)[0]
    print(question)
    for name, vectors, target in [('counts', counts, query), ('TF-IDF', keywords, query * weights)]:
        best = search(vectors, target, 1)[0]
        shares = vectors[best] * target / (vectors[best] @ target)
        print(f'{name:>7}: passage {best}', *[f'  {words[i]:<9}  {shares[i]:>3.0%}' for i in np.argsort(-shares)[:3]])
    print()
```

```text
Who gave the Scarecrow his brains?
 counts: passage 293   the        73%   his        10%   scarecrow  10%
 TF-IDF: passage 109   brains     83%   scarecrow  14%   who         3%

What happens when the Wicked Witch gets wet?
 counts: passage 293   the        88%   when        4%   what        4%
 TF-IDF: passage 106   witch      34%   gets       33%   wicked     29%

```

</Run>

* With plain counts, both questions lead to the same passage, one with many uses of "_the_".
* With TF-IDF, the first question finds a passage in which the Scarecrow asks Oz for brains.
* For the second question, TF-IDF finds a passage with "_witch_", "_gets_" and "_wicked_", but it is about the plan to kill her. The scene that we want has neither "_gets_" nor "_wet_": Dorothy pours water over the Witch, "_wetting her from head to foot_".

<Quiz hw="hw5" id="Q10">

**Q10** (0.2 pts): Suppose that you search a collection of medical reports, but use the IDF weights of the Oz books. What would go wrong? Name a word whose weight would be misleading, and explain why.

</Quiz>

## Embedding Models

An **embedding model** is a neural network that turns a whole text into one vector, so that texts with similar meanings get similar vectors. OpenAI offers some through its API. The function `embed()` uses text-embedding-3-small, the smallest one, with the `client` from [LLM API](../large_language_models/llm-api#first-request):

```python showLineNumbers
from openai import OpenAI

def embed(client: OpenAI, texts: list[str]) -> np.ndarray:
    vectors = []
    for i in range(0, len(texts), 500):
        response = client.embeddings.create(model='text-embedding-3-small', input=texts[i:i + 500])
        vectors += [item.embedding for item in response.data]
    return np.array(vectors)
```

* L3: `texts` are the texts to embed. The function returns a matrix with one row per text.
* L5: Send 500 texts at a time, because a request can have [at most 300,000 tokens](https://developers.openai.com/api/reference/resources/embeddings/methods/create) in total.

The word "_bat_" can be an animal or a piece of sports equipment. Let us compare two sentences with the words "_bird_" and "_baseball_":

<Run>

```python
vectors = embed(client, ['bird', 'baseball', 'A bat flew out of the cave.', 'He swung the bat and missed the ball.'])
print('numbers per text:', vectors.shape[1])
print(f"{'bird':>43} {'baseball':>9}")
for sentence, vector in zip(['A bat flew out of the cave.', 'He swung the bat and missed the ball.'], vectors[2:]):
    print(f'{sentence:<37}  {vector @ vectors[0]:.2f} {vector @ vectors[1]:>9.2f}')
```

```text
numbers per text: 1536
                                       bird  baseball
A bat flew out of the cave.            0.33      0.24
He swung the bat and missed the ball.  0.18      0.34
```

</Run>

* These embeddings have a [length of 1](https://developers.openai.com/api/docs/guides/embeddings), so the dot product `@` is already the cosine similarity.
* The first sentence is closer to "_bird_", and the second to "_baseball_", although both have the word "_bat_". The model takes the whole sentence into account.
* The similarities are lower than those between the words of our Word2Vec, but this does not mean that the model is worse. What counts is which of the two numbers in a row is higher.

<Quiz hw="hw5" id="Q11">

**Q11** (0.2 pts): A company has stored the embeddings of a million documents, and wants to switch to a better embedding model. Can it use the new model only for the questions of its users, and keep the stored embeddings? Why or why not?

</Quiz>

## Semantic Search

A search that compares embeddings instead of words is called **semantic search**. We only have to replace the vectors, and can use the same function `search()`:

<Run>

```python
embeddings = embed(client, passages)
question = 'What happens when the Wicked Witch gets wet?'
best = search(embeddings, embed(client, [question])[0], 3)
print('passages:', best)
print('\n'.join(passages[best[0]].splitlines()[-3:]))
```

```text
passages: [135, 136, 133]
This made Dorothy so very angry that she picked up the bucket of water that stood near and dashed it over the Witch, wetting her from head to foot.
Instantly the wicked woman gave a loud cry of fear, and then, as Dorothy looked at her in wonder, the Witch began to shrink and fall away.
"See what you have done!" she screamed. "In a minute I shall melt away."
```

</Run>

* The last lines of the first passage have the answer, although they share few words with the question.
* Embedding all six books costs less than \$0.01, because the model costs \$0.02 per million tokens (December 2026). It is done only once. After that, each question needs only an embedding of its own.

:::info
For millions of passages, comparing the question with every vector becomes slow. A **vector database** stores embeddings in a way that finds the most similar ones without looking at all of them, at the cost of missing one now and then.
:::

<Quiz hw="hw5" id="Q12">

**Q12** (0.2 pts): For what kind of question would you still choose keyword search over semantic search, and why?

</Quiz>

## Retrieval-Augmented Generation

A search finds passages, but the user wants an answer. In [**retrieval-augmented generation**](https://arxiv.org/abs/2005.11401) (RAG), a program puts the passages into the prompt, and an LLM writes the answer from them:

![A question and the passages of the books are turned into embeddings, a search finds the best passages, and an LLM gets them with the question and writes the answer](/img/distributional_semantics/rag.svg)

The function `answer()` performs the last step:

```python showLineNumbers
def answer(client: OpenAI, question: str, passages: list[str]) -> str:
    response = client.responses.create(
        model='gpt-6-luna',
        reasoning={'effort': 'none'},
        instructions='Answer the question in one sentence, using only the passages. If they do not have the answer, write "unknown".',
        input='\n\n'.join(['<passages>', *passages, '</passages>', question])
    )
    return response.output_text
```

* L1: `question` is the question of the user, and `passages` are the texts that the search has found. The function returns the answer.
* L5: Without this instruction, the model could answer from its training data, and we would not know whether the search has worked.
* L6: The tags show the model where the passages begin and end.

The next run answers both questions, with the three best passages of each search:

<Run>

```python
for question in ['Who gave the Scarecrow his brains?', 'What happens when the Wicked Witch gets wet?']:
    query = document_term_matrix([to_words(question)], vocab)[0] * weights
    print(question)
    for name, found in [('keywords', search(keywords, query, 3)), ('embeddings', search(embeddings, embed(client, [question])[0], 3))]:
        print(f'{name:>10}:', answer(client, question, [passages[i] for i in found]))
    print()
```

```text
Who gave the Scarecrow his brains?
  keywords: The Wizard of Oz gave the Scarecrow his brains.
embeddings: Oz gave the Scarecrow his brains.

What happens when the Wicked Witch gets wet?
  keywords: unknown
embeddings: She shrinks and melts away into a shapeless brown mass, then disappears.

```

</Run>

* Both searches are good enough for the first question. For the second, the LLM can only answer with the passages from the semantic search. The LLM is the same in all four cases, so an answer is only as good as the search.
* In three runs, the last answer had different words each time, but always said that she melts away.

Each request has three passages, about 700 tokens, instead of six books with about 320,000 tokens. The program also knows which passages it has sent, so it can show them to the user as sources. An application that answers from the documents of a company, or from pages on the web, can work in this way.

<Quiz hw="hw5" id="Q13">

**Q13** (0.2 pts): A RAG system gives a wrong answer. How do you find out whether the search or the LLM is at fault, and what would you change in each case?

</Quiz>

The embedding model understood which "_bat_" was meant, while Word2Vec has only one vector for this word. To do this, a network has to change the vector of a word depending on the words around it. [Sequence Modeling](/chapters/contextual_encoding/overview) shows how.

## References

1. Source: [src/distributional_semantics_in_llms.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/distributional_semantics_in_llms.py).
2. [Vector embeddings](https://developers.openai.com/api/docs/guides/embeddings), OpenAI documentation.
3. [Create embeddings](https://developers.openai.com/api/reference/resources/embeddings/methods/create), OpenAI API reference.
4. [text-embedding-3-small](https://developers.openai.com/api/docs/models/text-embedding-3-small), OpenAI documentation.
5. [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401), Lewis et al., NeurIPS, 2020.
