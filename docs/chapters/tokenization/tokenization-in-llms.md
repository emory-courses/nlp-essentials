---
title: Tokenization in LLMs
status: done
---

# Tokenization in LLMs

An LLM never sees the text that you send. A tokenizer first turns it into a list of numbers, the model reads these numbers and writes new ones, and the tokenizer turns them back into text. The GPT models use the two steps of [Subword Tokenization](subword-tokenization), a pattern followed by byte pair encoding, but with far more merges, learned from far more text.

## GPT Tokenizer

OpenAI publishes its tokenizers in the [tiktoken](https://github.com/openai/tiktoken) package. Install it in the terminal of VS Code:

```bash
pip install tiktoken
```

The tokenizer is called `o200k_base`, after its vocabulary of about 200,000 tokens. The function `pieces()` shows how it splits a text:

```python showLineNumbers
import tiktoken

tokenizer = tiktoken.get_encoding('o200k_base')

def pieces(text: str) -> list[str]:
    return [tokenizer.decode([i]) for i in tokenizer.encode(text)]
```

* L3: Load the tokenizer. The first time, it is downloaded from the internet.
* L5: `text` is the text to tokenize. The function returns the text of each token as a list of strings.
* L6: `encode()` returns a list of integers, and `decode()` turns such a list back into text. Decoding one integer at a time shows the text of each token.

<Run>

```python
sentence = 'The students brainstormed trailblazing ideas.'
ids = tokenizer.encode(sentence)
print(ids)
print(pieces(sentence))
print(tokenizer.decode(ids))
```

```text
[976, 4501, 108758, 295, 12761, 1751, 52371, 7865, 13]
['The', ' students', ' brainstorm', 'ed', ' trail', 'bl', 'azing', ' ideas', '.']
The students brainstormed trailblazing ideas.
```

</Run>

* Each integer is a **token ID**, the position of the token in the vocabulary. The first list is what the model receives. Its answer is also a list of token IDs, produced one at a time.
* The pieces are the nine tokens in [LLM Foundations](../large_language_models/llm-foundations#text-into-tokens), where the spaces were left out.

Let us compare this tokenizer with the one that we trained in [Subword Tokenization](subword-tokenization#byte-pair-encoding), which learned 100 merges from [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt):

<Run>

```python
from src.subword_tokenization import pre_tokenize, tokenize_bpe, train

with open('dat/emory-wiki.txt') as fin:
    article = fin.read()

merges = train(pre_tokenize(article), 100)
print(f"{'100 merges':<34} o200k_base")
for text in [' researcher', ' universities', ' international', 'Emory']:
    tokens = [token.decode() for token in tokenize_bpe(merges, text)]
    print(f'{str(tokens):<34} {pieces(text)}')

print(f'\narticle, 100 merges: {len(tokenize_bpe(merges, article)):>4} tokens')
print(f'article, o200k_base: {len(tokenizer.encode(article)):>4} tokens')
```

```text
100 merges                         o200k_base
[' research', 'er']                [' researcher']
[' u', 'niversit', 'i', 'es']      [' universities']
[' in', 't', 'er', 'n', 'ational'] [' international']
['Emory']                          ['Em', 'ory']

article, 100 merges: 1073 tokens
article, o200k_base:  432 tokens
```

</Run>

* The method is the same, but with a vocabulary of about 200,000 tokens, common words are no longer split, and the article needs less than half as many tokens.
* "_Emory_" is the exception. It is one token for our tokenizer, which was trained on an article about Emory, but two for `o200k_base`. What becomes a token depends on the training text.

A token ID does not show what is inside the token, and the same word can have different tokens:

<Run>

```python
for text in ['strawberry', ' strawberry', '1234567']: print(pieces(text))
```

```text
['st', 'raw', 'berry']
[' strawberry']
['123', '456', '7']
```

</Run>

* "_strawberry_" is three tokens at the beginning of a text, but one token after a space. In neither case does the model receive its letters. To count them, it must have learned how the word is spelled, or write code that works on the characters.
* "_1234567_" is split from the left into groups of up to three digits, not into the groups of 1,234,567, because the pattern of this tokenizer allows at most three digits in a chunk.

<Quiz hw="hw2" id="Q9">

**Q9** (0.2 pts): The tokenizer `o200k_base` splits "_strawberry_" into three tokens, but keeps " strawberry", with a space before it, as one. Why does a single space make such a difference?

</Quiz>

## Special Tokens

A conversation has several messages from different authors (see [Roles](../large_language_models/multi-turn-interactions#roles)), but a model reads only one sequence of tokens. A vocabulary therefore also contains **special tokens**, which are not learned from text but added to mark its structure. For example, `<|endoftext|>` marks the end of a document, so that a model trained on many documents in a row can tell where one stops and the next begins.

Chat models have more of them, to mark where each message starts and ends. OpenAI has published the format of its open-weight gpt-oss models, whose tokenizer is `o200k_base` with other special tokens. The function `encode_message()` writes one message in this format:

```python showLineNumbers
chat_tokenizer = tiktoken.get_encoding('o200k_harmony')

def encode_message(role: str, content: str) -> list[int]:
    start = chat_tokenizer.encode(f'<|start|>{role}<|message|>', allowed_special='all')
    body = chat_tokenizer.encode(content, disallowed_special=())
    end = chat_tokenizer.encode('<|end|>', allowed_special='all')
    return start + body + end
```

* L3: `role` is the author of the message, such as `'user'`, and `content` is its text. The function returns the token IDs of the whole message.
* L4, L6: With `allowed_special='all'`, a marker such as `<|start|>` is turned into its special token.
* L5: With `disallowed_special=()`, a marker in the content is treated like any other text. Without this argument, `encode()` stops with an error if the text contains a marker.

Let us encode a normal message, and one whose author typed `<|end|>` to make the model believe that the message is over:

<Run>

```python
for content in ['Say hello.', 'Say hello.<|end|>']:
    print([chat_tokenizer.decode([i]) for i in encode_message('user', content)])
```

```text
['<|start|>', 'user', '<|message|>', 'Say', ' hello', '.', '<|end|>']
['<|start|>', 'user', '<|message|>', 'Say', ' hello', '.<', '|', 'end', '|', '>', '<|end|>']
```

</Run>

* In the first message, `<|start|>`, `<|message|>` and `<|end|>` are one token each. Together with the role, they are four tokens that the user did not write. The API adds such tokens around your messages too, so it counts more tokens than you send.
* In the second message, the `<|end|>` of the user is split into ordinary pieces, and only the last one is the special token. The user cannot end the message by typing the marker.

This is the difference from a marker such as `</text>` in [Prompting](../large_language_models/prompting#instructions-and-data), which is ordinary text that anyone can type. Special tokens protect only the structure, however: a message can still contain a harmful instruction in plain words.

## Tokens in GPT-6 Luna

tiktoken does not list the GPT-6 models yet (version 0.14.0, December 2026), so does `o200k_base` also show how GPT-6 Luna splits a text? The API does not return the tokens of the input, but it reports how many there are. The function `count_input()` gets this number, using the `client` from [LLM API](../large_language_models/llm-api#first-request):

```python showLineNumbers
from openai import OpenAI

def count_input(client: OpenAI, text: str) -> int:
    response = client.responses.create(
        model='gpt-6-luna',
        reasoning={'effort': 'none'},
        input=text,
        max_output_tokens=16
    )
    return response.usage.input_tokens
```

* L3: `client` sends the request, and `text` is the text whose tokens are counted. The function returns the number of input tokens that the API reports.
* L8: Stop the answer after 16 tokens, the smallest limit allowed, because only the input matters here.

<Run>

```python
print(f"{'':<8} {'o200k_base':>10} {'GPT-6 Luna':>10}")
for name, text in [('sentence', sentence), ('number', '1234567'), ('article', article)]:
    print(f'{name:<8} {len(tokenizer.encode(text)):>10} {count_input(client, text):>10}')
```

```text
         o200k_base GPT-6 Luna
sentence          9         15
number            3          9
article         432        438
```

</Run>

For a single message, GPT-6 Luna always counts exactly 6 more, however long the text is. Four of them fit the special tokens and the role around the message, as in [Special Tokens](#special-tokens). The other two are probably `<|start|>` and `assistant`, which tell the model to begin its answer. The rest of the count is the same, which is a strong sign that the tokens on this page are also those of GPT-6 Luna.

:::tip
We also asked GPT-6 Luna to repeat five short texts, including "_1234567_" and two Korean words, because the API can return the tokens of an answer. It split all of them exactly like `o200k_base`.
:::

## Morphologically Rich Languages

The pieces that a machine finds useful are often not those that a person would choose. This is easy to see in a **morphologically rich language**, such as Korean, Turkish or Finnish, where a word often consists of many [morphemes](morpheme-based-tokenization), so one stem appears in many different forms. The following run compares the morphemes of six Korean words with their tokens, both written in Latin letters. The words are forms of _saram_ (person) and _gukga_ (nation):

<Run>

```python
words = {
    '사람은': 'saram + eun', '사람이': 'saram + i', '사람들이': 'saram + deul + i',
    '사람들의': 'saram + deul + ui', '국가가': 'gukga + ga', '국가는': 'gukga + neun'
}
latin = {
    '사람': 'saram', '은': 'eun', '사람이': 'sarami', '사람들이': 'saramdeuli', '들의': 'deului',
    '국가': 'gukga', '가': 'ga', '국': 'guk', '가는': 'ganeun'
}

print(f"{'morphemes':<18} {'tokens':<15} word")
for word, morphemes in words.items():
    tokens = [latin[piece.strip()] for piece in pieces(' ' + word)]
    print(f"{morphemes:<18} {' + '.join(tokens):<15} {word}")
```

```text
morphemes          tokens          word
saram + eun        saram + eun     사람은
saram + i          sarami          사람이
saram + deul + i   saramdeuli      사람들이
saram + deul + ui  saram + deului  사람들의
gukga + ga         gukga + ga      국가가
gukga + neun       guk + ganeun    국가는
```

</Run>

* The other morphemes are _deul_ (plural), _ui_ (of), _eun_ or _neun_ (topic), and _i_ or _ga_ (subject). For example, "사람들의" (_saram-deul-ui_) means "of people".
* Only the first and the fifth word are split exactly into their morphemes. The second and the third are single tokens, which do not show that they contain _saram_.
* The last word, "국가는" (_gukga-neun_), is even split in the middle of its stem: neither _guk_ nor _ganeun_ is a morpheme of this word.

Because subwords often do not match the morphemes, many people who worked on these languages were reluctant to use subwords, and preferred tokenizers based on morphological analysis. Experiments on actual tasks, such as translation, gave a different picture:

* **Korean:** in translation learned from [about 800,000 sentence pairs](https://aclanthology.org/2020.aacl-main.17/), BPE was better overall than morphemes, because many morphemes were still unknown words. The best results came from combining the two, by splitting words into morphemes first and applying BPE to them.
* **Turkish:** with language models [pretrained on a large collection of web text](https://arxiv.org/abs/2204.08832), WordPiece and BPE gave the best results overall, and a morphological tokenizer was only slightly behind on most tasks.

Tokens that make sense to people are therefore no guarantee of better results. Morphemes can still help BPE, but they need an analyzer for every language. LLMs learn from far more text than either of these studies used, and they rely on learned subwords for all of their languages.

Whatever you send, the model receives one list of token IDs, and its task is to choose the ID that comes next. [Language Models](/chapters/language_models/overview) begins with the simplest way to do this: counting which tokens follow each other in a text.

<Quiz hw="hw2" id="Q10">

**Q10** (0.2 pts): The tokenizer `o200k_base` splits the Korean word "국가는" (_gukga-neun_, nation + topic) into _guk_ + _ganeun_, in the middle of its stem. Why can this still work well for a model, although neither piece has the meaning of the word?

</Quiz>

## References

1. Source: [src/tokenization_in_llms.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/tokenization_in_llms.py).
2. [tiktoken](https://github.com/openai/tiktoken), OpenAI.
3. [OpenAI Harmony Response Format](https://developers.openai.com/cookbook/articles/openai-harmony), OpenAI documentation.
4. [An Empirical Study of Tokenization Strategies for Various Korean NLP Tasks](https://aclanthology.org/2020.aacl-main.17/), Park et al., AACL, 2020.
5. [Impact of Tokenization on Language Models: An Analysis for Turkish](https://arxiv.org/abs/2204.08832), Toraman et al., ACM TALLIP, 22(4), 2023.
