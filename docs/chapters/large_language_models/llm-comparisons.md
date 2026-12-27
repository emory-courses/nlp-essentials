---
title: LLM Comparisons
status: done
---

# LLM Comparisons

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';
import ScatterChart from '@site/src/components/ScatterChart';

Many LLMs are available, and no single one is best for every purpose. Choosing one is a trade-off among capability, price, and **context window**, the most tokens that a model can handle in one request, including its output.

:::tip
The model names, prices and benchmark data on this page were recorded on December 24, 2026. They change often; check the linked sources for current values.
:::

## Closed and Open-Weight Models

LLMs fall into two kinds, depending on whether the provider lets you have the model itself:

* A **closed** model is used through its provider's service. Examples are [GPT](https://developers.openai.com/api/docs/models) (OpenAI), [Claude](https://platform.claude.com/docs/en/about-claude/models/overview) (Anthropic), and [Gemini](https://aistudio.google.com/docs/models) (Google).
* An **open-weight** model can be downloaded and run on your own hardware. Examples include [Qwen](https://github.com/QwenLM) (Alibaba), [Gemma](https://ai.google.dev/gemma) (Google), [GPT-OSS](https://openai.com/open-models/) (OpenAI), and [Llama](https://www.llama.com/) (Meta).

Neither kind is better in general. Each trades strengths against costs.

<table>
<thead><tr><th></th><th>Closed</th><th>Open-weight</th></tr></thead>
<tbody>
<tr><td><b>Pros</b></td><td><ul><li>Usually the strongest models available.</li><li>Nothing to set up: one API call and you are running.</li><li>The provider handles hardware, scaling, and updates.</li><li>Cost is pay-as-you-go, with no upfront investment.</li></ul></td><td><ul><li>Your data stays on your own machines.</li><li>You can fine-tune the model on your own data.</li><li>The model never changes unless you change it, so results are reproducible.</li><li>Cost per request can be low at high volume, and you can inspect and modify the model.</li></ul></td></tr>
<tr><td><b>Cons</b></td><td><ul><li>Your inputs are sent to a third party.</li><li>The provider can update or retire a model, which may change your results.</li><li>Costs grow with usage, and prices and rate limits are set by the provider.</li><li>You cannot inspect or modify the model.</li></ul></td><td><ul><li>You need GPUs and the expertise to serve the model.</li><li>The strongest open-weight models are often a step behind the strongest closed ones.</li><li>Hardware costs are paid whether or not the model is busy.</li><li>You are responsible for scaling, updates, and safety.</li></ul></td></tr>
</tbody>
</table>

A common approach is to prototype with a closed model, then move to an open-weight one if privacy, cost at scale, or control becomes the deciding factor.

:::info
An open-weight model is not necessarily open-source; the weights are released, but the training data, training code, or license terms may not be.
A fine-tuned model is an existing model that has been trained further on data for a specific task.
:::

<Quiz hw="hw1" id="Q7">

**Q7** (0.3 pts): Describe one research experiment that is possible only with an open-weight model, and one for which a closed model is the better choice even though its results may not be reproducible. Explain why.

</Quiz>

## Price and Context Window

Providers charge by the token, with separate prices for input and output. The table shows standard prices in US dollars per one million tokens.

| Provider | Model | Input | Output | Context window |
|---|---|---:|---:|---:|
| OpenAI | GPT-6.3 Astra | 8.00 | 40.00 | 1.05M |
| OpenAI | GPT-6.2 Sol | 2.00 | 10.00 | 1.05M |
| OpenAI | GPT-6.1 Terra | 1.00 | 5.00 | 1.05M |
| OpenAI | GPT-6 Luna | 0.10 | 0.50 | 1.05M |
| Anthropic | Claude Fable 5.2 | 8.00 | 40.00 | 1M |
| Anthropic | Claude Opus 5.6 | 4.00 | 20.00 | 1M |
| Anthropic | Claude Sonnet 5.6 | 2.00 | 10.00 | 1M |
| Anthropic | Claude Haiku 5.5 | 0.10 | 0.50 | 1M |
| Google | Gemini 4 Carbon | 4.00 | 20.00 | 1M |
| Google | Gemini 4 Neon | 3.00 | 15.00 | 1M |
| Google | Gemini 4 Hydrogen | 1.50 | 7.50 | 1M |
| Google | Gemini 3.8 Flash | 0.75 | 3.75 | 1M |

Sources: [OpenAI](https://developers.openai.com/api/docs/pricing), [Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview), [Google](https://aistudio.google.com/docs/pricing). The Gemini 3.8 Flash price is scheduled to double on January 1, 2027.

Some models charge more for long inputs. Claude Haiku 5.5 costs 0.50 (input) and 2.50 (output) when the input is over 100,000 tokens, and the OpenAI models cost twice as much for input and 1.5 times as much for output when the input is over 272,000 tokens.

## Benchmarks

A **benchmark** is a fixed set of tasks with a scoring rule, used to compare models. Different benchmarks measure different things:

* [Epoch Capabilities Index](https://epoch.ai/eci) (Overall): a single score that combines many benchmarks, so models can be compared over several years.
* [FrontierCode](https://epoch.ai/benchmarks/frontiercode) (Coding): hard issues from real open-source projects, where a model's fix is graded against hidden tests and a rubric written by the project's maintainers.
* [GPQA Diamond](https://epoch.ai/benchmarks/gpqa-diamond) (Science): graduate-level science multiple-choice questions.
* [ARC-AGI-2](https://arcprize.org/leaderboard) (Puzzle): puzzles that require inferring a new rule from a few examples.

Each chart shows one dot per model at the date it was released; hover over a dot to see the model.

<Tabs>
<TabItem value="eci" label="Overall" default>

<ScatterChart name="eci" start="2024-10-01" yLabel="Epoch Capabilities Index" />

</TabItem>
<TabItem value="coding" label="Coding">

<ScatterChart name="coding" scale={100} yLabel="FrontierCode score" />

</TabItem>
<TabItem value="knowledge" label="Science">

<ScatterChart name="knowledge" scale={100} unit="%" start="2024-01-01" yLabel="GPQA Diamond score" />

</TabItem>
<TabItem value="arc" label="Puzzle">

<ScatterChart name="puzzle" scale={100} unit="%" start="2025-03-01" yLabel="ARC-AGI-2 score" />

</TabItem>
</Tabs>

The charts use data from [Epoch AI](https://epoch.ai/data) (CC BY 4.0). Not every model in the price table has a score on every tab. Each dot is the model's best score across the settings Epoch tested, which is often the most expensive one to get; compare it with the prices above.

## Benchmark Limitations

Before trusting a score, ask:

1. **What is tested?** A high score on puzzles says little about writing a polite email. This is why the leader is not the same on every tab above.
2. **How is it scored?** Exact-match answers, human votes, and model-graded answers have different weaknesses.
3. **Could the model have seen the test?** Public questions can end up in training data.
4. **What did it cost?** A small gain may not justify a much higher price.
5. **Is the difference large enough to matter?** Close scores may reverse on another day. On the Science tab, the top eight models are within one point of each other, so the benchmark can no longer tell them apart.

Prices and scores tell you which model to choose, but not how to use it in a program. [LLM API](llm-api) sends the first requests, and shows what they cost.

<Quiz hw="hw1" id="Q8">

**Q8** (0.3 pts): A startup is building a tool that reads a bug report and proposes a code fix. It will handle 50,000 requests a month through a closed model's API, and each request sends about 20,000 input tokens (the report plus the relevant source files) and gets back about 1,000 output tokens. The monthly model budget is \$1,500, the service will run all of 2027, and the team can afford to pay for only one model. Using the prices and charts on this page, which model would you choose? Justify your choice by considering the task, the benchmark that fits it, the estimated monthly cost, and the risks in your estimate, and say what you would test before committing.

</Quiz>

## References

1. [Pricing](https://developers.openai.com/api/docs/pricing), OpenAI documentation.
2. [Models overview](https://platform.claude.com/docs/en/about-claude/models/overview), Anthropic documentation.
3. [Pricing](https://aistudio.google.com/docs/pricing), Google documentation.
4. [Data on AI](https://epoch.ai/data), Epoch AI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
5. [GPQA: A Graduate-Level Google-Proof Q&A Benchmark](https://arxiv.org/abs/2311.12022), Rein et al., COLM, 2024.
6. [ARC-AGI-2: A New Challenge for Frontier AI Reasoning Systems](https://arxiv.org/abs/2505.11831), Chollet et al., arXiv, 2025.
