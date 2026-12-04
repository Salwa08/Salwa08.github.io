---
title: From Tokens to Silicon
description: An illustrated guide to the systems that turn a prompt into the next token.
kind: Illustrated guide
status: In progress
order: 1
writing: true
---

## On the drawing board

The guide follows one request across three scales. First come token positions and their representations. Next come the keys and values carried between decoding steps. Finally come the memory reads and kernel launches that make the next step possible.

## Companion reading

[What fits in a KV cache?](/notes/what-fits-in-a-kv-cache/) gives the memory arithmetic behind the middle scale. The [Inference Engineering Lab](/lab/inference-engineering-lab/) holds the experimental questions behind the diagrams.
