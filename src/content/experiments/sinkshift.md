---
title: SinkShift
description: A mechanistic investigation of attention sinks.
kind: Mechanistic interpretability
status: In progress
order: 3
---

## Open question

What changes downstream when a head assigns a large share of attention to the first token? An attention map shows where the weights go. Understanding the contribution also requires following the value vectors.

## Starting point

Compare a head’s attention weights with the weighted values that reach its output. Keep prompt and token position fixed when considering interventions. The related [interactive paper explainer](/artifacts/when-attention-wants-to-do-nothing/) gives this question a visual starting point.
