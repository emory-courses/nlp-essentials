---
title: Tokenization in LLMs
status: in-progress
---

# Tokenization in LLMs

Many LLMs, including the GPT models, tokenize text with a [pattern](subword-tokenization#pre-tokenization) followed by [byte pair encoding](subword-tokenization), but with far more merges, learned from far more text. Every request to a model is tokenized before the model reads it, so its price is counted in these tokens.

## GPT Tokenizer

OpenAI publishes its tokenizers in the [tiktoken](https://github.com/openai/tiktoken) package. Install it in the terminal of VS Code:

```bash
pip install tiktoken
```

The tokenizer is called `o200k_base`, after its vocabulary of about 200,000 tokens:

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
print(tokenizer.encode(sentence))
print(pieces(sentence))
```

```text
[976, 4501, 108758, 295, 12761, 1751, 52371, 7865, 13]
['The', ' students', ' brainstorm', 'ed', ' trail', 'bl', 'azing', ' ideas', '.']
```

</Run>

Each integer is a **token ID**, the position of the token in the vocabulary. The list of IDs is what the model receives as its input. The pieces are the nine tokens in [LLM Foundations](../large_language_models/llm-foundations#text-into-tokens), where the spaces were left out.

:::tip
tiktoken does not list the GPT-6 models yet (version 0.14.0, December 2026). We compared `o200k_base` with the `input_tokens` that the API counts for GPT-6 Luna on 12 texts, including code and several languages. The API always counted exactly 6 more, the fixed tokens explained in [LLM API](../large_language_models/llm-api).
:::

## Words and Numbers

The same word can be split in different ways, depending on what is around it:

<Run>

```python
for text in ['strawberry', ' strawberry', 'unhappiness', ' unhappiness', '1234567']: print(pieces(text))
```

```text
['st', 'raw', 'berry']
[' strawberry']
['un', 'h', 'appiness']
[' unh', 'appiness']
['123', '456', '7']
```

</Run>

* "_strawberry_" is three tokens at the beginning of a text, but one token after a space, where the word usually appears.
* "_1234567_" is split from the left into groups of up to three digits, not into the groups of 1,234,567. The pattern of this tokenizer allows at most three digits in a chunk.

<Quiz hw="hw2" id="Q8">

**Q8** (0.2 pts): Why can an LLM fail to count the letters of a word that it uses correctly, and how can you get a reliable answer?

</Quiz>

## Token Counts

Prices are given per million tokens, so it is useful to know how many tokens a text has before sending it. The number depends on the kind of text:

<Run>

```python
samples = {}
for name, path in [('story', 'dat/chronicles_of_narnia.txt'), ('article', 'dat/emory-wiki.txt'), ('code', 'src/llm_api.py')]:
    with open(path) as fin:
        samples[name] = fin.read()

samples['digits'] = '1234567890' * 100

print(f"{'':<8} {'chars':>8} {'tokens':>8} {'chars/token':>12}")
for name, sample in samples.items():
    n = len(tokenizer.encode(sample))
    print(f'{name:<8} {len(sample):>8} {n:>8} {len(sample) / n:>12.1f}')
```

```text
            chars   tokens  chars/token
story     1783386   423745          4.2
article      2144      432          5.0
code         1481      323          4.6
digits       1000      334          3.0
```

</Run>

* In English prose, a token is between four and five characters long on average. [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt) has 305 words separated by spaces and 432 tokens, about 1.4 tokens for each word.
* The last sample repeats the ten digits 100 times. Digits need the most tokens for their length, because no token has more than three of them.

With these numbers, you can estimate a price. If 1,000 requests each contain [emory-wiki.txt](https://github.com/emory-courses/nlp-essentials/blob/main/dat/emory-wiki.txt), they send 432,000 tokens of it, which cost about \$0.04 with GPT-6 Luna and \$3.46 with GPT-6.3 Astra (see [Price and Context Window](../large_language_models/llm-comparisons#price-and-context-window)). The instructions, the questions and the answers come on top of that.

An estimate is enough for planning. For the exact numbers, read the `usage` of a response, which also includes the tokens that the API adds and those spent on reasoning.

## Languages

The same content can need very different numbers of tokens in different languages. The Universal Declaration of Human Rights has been translated into hundreds of languages, which makes it a good text for a comparison. The code counts its tokens in [five languages](https://github.com/emory-courses/nlp-essentials/tree/main/dat/udhr) with the tokenizer of GPT-2 (2019), which has 50,257 tokens, and with `o200k_base` (2024):

```python showLineNumbers
gpt2 = tiktoken.get_encoding('gpt2')

def count_tokens(language: str) -> tuple[int, int, int]:
    with open(f'dat/udhr/{language}.txt') as fin:
        text = fin.read()
    return len(text), len(gpt2.encode(text)), len(tokenizer.encode(text))
```

* L3: `language` is the name of a file without its extension, such as `'korean'`. The function returns three numbers: the characters of the text, its GPT-2 tokens, and its `o200k_base` tokens.

<Run>

```python
languages = ['english', 'spanish', 'korean', 'hindi', 'amharic']
print(f"{'':<8} {'chars':>6} {'gpt2':>6} {'o200k':>6}")
for language in languages:
    chars, old, new = count_tokens(language)
    print(f'{language:<8} {chars:>6} {old:>6} {new:>6}')
```

```text
          chars   gpt2  o200k
english   10637   2035   2017
spanish   11887   4037   2453
korean     4715   9943   2743
hindi     10835  16896   3178
amharic    5462  16223  10843
```

</Run>

With GPT-2, the Hindi text needs over eight times as many tokens as the English one, and the Korean text almost five times. With `o200k_base`, these drop to about 1.6 and 1.4 times, so a larger vocabulary learned from more languages has closed much of the gap. It has not closed it for every language: Amharic, spoken by tens of millions of people in Ethiopia, still needs more than five times as many tokens as English.

<Quiz hw="hw2" id="Q9">

**Q9** (0.2 pts): Two texts have the same meaning, but one needs three times as many tokens as the other. What are the consequences for someone using an LLM, besides the price?

</Quiz>

## Morphologically Rich Languages

In a **morphologically rich language**, such as Korean, Turkish or Finnish, a word often consists of many morphemes, so one stem appears in many different forms. For example, the Korean word "사람들의" (_saram-deul-ui_, "of people") consists of _saram_ (person), _deul_ (plural) and _ui_ (of). Let us see how `o200k_base` splits six forms of two nouns, _saram_ and _gukga_ (nation):

<Run>

```python
words = {
    '사람은': 'saram-eun', '사람이': 'saram-i', '사람들이': 'saram-deul-i',
    '사람들의': 'saram-deul-ui', '국가가': 'gukga-ga', '국가는': 'gukga-neun'
}
for word, sound in words.items(): print(f'{sound:>13}: {pieces(" " + word)}')
```

```text
    saram-eun: [' 사람', '은']
      saram-i: [' 사람이']
 saram-deul-i: [' 사람들이']
saram-deul-ui: [' 사람', '들의']
     gukga-ga: [' 국가', '가']
   gukga-neun: [' 국', '가는']
```

</Run>

The table shows the same words in Latin letters, with `+` between two morphemes or two tokens:

| Word | Meaning | Morphemes | Tokens |
|---|---|---|---|
| 사람은 | person (topic) | saram + eun | saram + eun |
| 사람이 | person (subject) | saram + i | sarami |
| 사람들이 | people (subject) | saram + deul + i | saramdeuli |
| 사람들의 | of people | saram + deul + ui | saram + deului |
| 국가가 | nation (subject) | gukga + ga | gukga + ga |
| 국가는 | nation (topic) | gukga + neun | guk + ganeun |

* Only "사람은" and "국가가" are split exactly into their morphemes. "사람이" and "사람들이" are single tokens, which do not show that they contain _saram_.
* "국가는" is even split in the middle of its stem: neither _guk_ nor _ganeun_ is a morpheme of this word.

The tokenizer of GPT-2 does not find any of these pieces in "국가는":

<Run>

```python
word = ' 국가는'
print(len(word.encode()), 'bytes,', len(gpt2.encode(word)), 'tokens')
print([gpt2.decode([i]) for i in gpt2.encode(word)])
```

```text
10 bytes, 10 tokens
[' ', '�', '�', '�', '�', '�', '�', '�', '�', '�']
```

</Run>

Each of the three characters takes three bytes, and every byte is a token of its own. One byte of a character cannot be shown alone, so Python prints a � instead, but all tokens together still give back the exact word. Much of the Korean text is split into such small pieces, which is why it needs so many tokens with GPT-2.

Because subwords often do not match the morphemes, many people who worked on these languages were reluctant to use subwords, and preferred tokenizers based on morphological analysis. Experiments on end tasks gave a different picture:

* **Korean:** in translation learned from [about 800,000 sentence pairs](https://aclanthology.org/2020.aacl-main.17/), BPE was better overall than morphemes, because many morphemes were still unknown words. The best results came from combining the two, by splitting words into morphemes first and applying BPE to them.
* **Turkish:** with language models [pretrained on a large collection of web text](https://arxiv.org/abs/2204.08832), BPE and WordPiece gave the best results, and a morphological tokenizer was only slightly behind.

Tokens that make sense to people are therefore no guarantee of better results. Morphemes can still help BPE, but they need an analyzer for every language. LLMs learn from far more text than either of these studies used, and they rely on learned subwords for all of their languages.

<Quiz hw="hw2" id="Q10">

**Q10** (0.2 pts): The tokenizer `o200k_base` splits the Korean word "국가는" (_gukga-neun_, nation + topic) into _guk_ + _ganeun_, in the middle of its stem. Why can this still work well for a model, although neither piece has the meaning of the word?

</Quiz>

## Special Tokens

A vocabulary also contains **special tokens**, which are not learned from text but added to mark its structure. For example, `<|endoftext|>` marks the end of a document, so that a model trained on many documents in a row can tell where one stops and the next begins.

Chat models have more of them, to mark where each message starts and ends and whether it comes from the developer, the user or the model (see [Roles](../large_language_models/multi-turn-interactions#roles)). OpenAI's open-weight gpt-oss models, for example, read a user's message in this form:

```text
<|start|>user<|message|>Say hello.<|end|>
```

You never write these tokens yourself when you use the API, which adds them around your messages.

## References

1. Source: [src/tokenization_in_llms.py](https://github.com/emory-courses/nlp-essentials/blob/main/src/tokenization_in_llms.py).
2. [tiktoken](https://github.com/openai/tiktoken), OpenAI.
3. [OpenAI Harmony Response Format](https://developers.openai.com/cookbook/articles/openai-harmony), OpenAI documentation.
4. [Universal Declaration of Human Rights](https://www.ohchr.org/en/human-rights/universal-declaration/universal-declaration-human-rights/about-universal-declaration-human-rights-translation-project), United Nations. The texts are from the [udhr](https://github.com/wooorm/udhr) package.
5. [An Empirical Study of Tokenization Strategies for Various Korean NLP Tasks](https://aclanthology.org/2020.aacl-main.17/), Park et al., AACL, 2020.
6. [Impact of Tokenization on Language Models: An Analysis for Turkish](https://arxiv.org/abs/2204.08832), Toraman et al., ACM TALLIP, 22(4), 2023.
