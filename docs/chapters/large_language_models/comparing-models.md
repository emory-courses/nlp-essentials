---
title: Comparing Models
---

# Comparing Models

Many LLMs are available, and no single one is best for every purpose. This page describes what to compare.

:::info
The model names, prices, and scores on this page were recorded on **December 9, 2026**. They change often; check the linked sources for current values.
:::

## Closed and Open-Weight Models

* A **closed** model is used through its provider's service. Examples are [GPT](https://developers.openai.com/api/docs/models) (OpenAI), [Claude](https://platform.claude.com/docs/en/about-claude/models/overview) (Anthropic), and [Gemini](https://aistudio.google.com/docs/models) (Google).
* An **open-weight** model can be downloaded and run on your own hardware. Examples include [Llama](https://www.llama.com/) (Meta), [Qwen](https://github.com/QwenLM) (Alibaba), [Gemma](https://ai.google.dev/gemma) (Google), and [gpt-oss](https://openai.com/open-models/) (OpenAI).

<Quiz topic="large_language_models" id="Q8">

**Q8**: You are building a tool that summarizes patient records. What would make you prefer an open-weight model, and what would make you prefer a closed one?

</Quiz>

## Price and Context Window

Providers charge by the token, with separate prices for input and output. The table shows standard prices in US dollars per one million tokens.

| Provider | Model | Input | Output | Context window |
|---|---|---:|---:|---:|
| OpenAI | GPT-6.2 Astra | 8.00 | 40.00 | 1.05M |
| OpenAI | GPT-6.2 Sol | 2.00 | 10.00 | 1.05M |
| OpenAI | GPT-6 Luna | 0.10 | 0.50 | 1.05M |
| Anthropic | Claude Fable 5.2 | 8.00 | 40.00 | 1M |
| Anthropic | Claude Opus 5.5 | 4.00 | 20.00 | 1M |
| Anthropic | Claude Sonnet 5.5 | 2.00 | 10.00 | 1M |
| Anthropic | Claude Haiku 5.5 | from 0.10 | from 0.50 | 1M |
| Google | Gemini 4 Carbon | 4.00 | 20.00 | 1M |
| Google | Gemini 4 Neon | 3.00 | 15.00 | 1M |
| Google | Gemini 3.8 Flash | 0.75 | 3.75 | (not listed) |

Sources: [OpenAI](https://developers.openai.com/api/docs/pricing), [Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview), [Google](https://aistudio.google.com/docs/pricing). The Gemini 3.8 Flash price is scheduled to double on January 1, 2027.

## Benchmarks

A **benchmark** is a fixed set of tasks with a scoring rule, used to compare models. Different benchmarks measure different things:

* [Artificial Analysis Intelligence Index](https://artificialanalysis.ai/leaderboards/models): a single score combining several tests.
* [Arena](https://arena.ai/leaderboard/text): people compare two anonymous responses and vote for the better one.
* [ARC-AGI-2](https://arcprize.org/leaderboard): puzzles that require inferring a new rule from a few examples.

| Model | Intelligence Index | Arena rating (rank) | ARC-AGI-2 |
|---|---:|---:|---:|
| GPT-6.2 Astra | 62 | not in top 15 | **95.8%** |
| GPT-6.2 Sol | 57 | not in top 15 | 85.8% |
| GPT-6 Luna | 28 | not in top 15 | 59.3% |
| Claude Fable 5.2 | **65** | 1,502 (8) | 93.8% |
| Claude Opus 5.5 | 59 | 1,507 (5) | 93.3% |
| Claude Sonnet 5.5 | 55 | not in top 15 | 83.9% |
| Claude Haiku 5.5 | 37 | not in top 15 | 61.3% |
| Gemini 4 Carbon | 60 | **1,527** (1) | 94.2% |
| Gemini 4 Neon | 62 | 1,512 (3) | 93.8% |

Each benchmark has a different leader (in bold): Claude Fable 5.2, Gemini 4 Carbon, and GPT-6.2 Astra. The Arena ratings are dated November 22, 2026. Providers offer several effort settings for a model; the first two columns report a high setting.

## Reading a Benchmark

Before trusting a score, ask:

1. **What is tested?** A high score on puzzles says little about writing a polite email.
2. **How is it scored?** Exact-match answers, human votes, and model-graded answers have different weaknesses.
3. **Could the model have seen the test?** Public questions can end up in training data.
4. **What did it cost?** A small gain may not justify a much higher price.
5. **Is the difference large enough to matter?** Close scores may reverse on another day.

The most reliable benchmark for your application is a test set you build from your own task, which is the subject of [Evaluation](evaluation).

<Quiz topic="large_language_models" id="Q9">

**Q9**: Why can a model that ranks first on a benchmark still be a poor choice for your application?

</Quiz>
