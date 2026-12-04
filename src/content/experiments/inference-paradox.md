---
title: InferenceParadox
description: Experimental notebooks for puzzling behavior in language model inference.
kind: Experimental notebooks
status: In progress
order: 2
---

## A question for the notebooks

When can higher throughput coincide with a slower response for a single request? A useful starting point is to write down exactly which clock each metric uses.

## Notebook outline

Sketch two requests arriving at different times. Mark arrival, first token, and completion for each. Then compare total generated tokens per second across both requests with the waiting time seen by the second reader.
