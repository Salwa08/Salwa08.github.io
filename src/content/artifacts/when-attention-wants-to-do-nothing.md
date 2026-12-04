---
title: When Attention Wants to Do Nothing
description: An interactive paper explainer on attention sinks and the first token.
kind: Paper explainer
status: Public notebook
order: 2
---

## Inside the notebook

Why does an attention head keep looking at the first token? This interactive marimo notebook explores the idea that a head can direct attention somewhere with little effect on the information it mixes into the current position. The notebook accompanies Barbero et al.’s [*Why do LLMs attend to the first token?*](https://arxiv.org/abs/2504.02732).

Inspect a head in `distilgpt2`, change the prompt, and compare the first-token weights across layers. A toy mixing model lets you explore the intuition separately.

[Open the public marimo notebook on GitHub](https://github.com/Salwa08/attention-sinks-molab)
