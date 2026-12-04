---
title: Inference Engineering Lab
description: A hands-on investigation of the path from prompt processing to token generation.
kind: GPU experiments
status: In progress
order: 1
---

## The question

Why can a server read a prompt quickly and still take its time producing the reply? I want to trace one request through prefill and decode, then connect what the user sees to the work the GPU does.

## An experiment to try

Hold the model, precision, hardware, and output length fixed. Vary the prompt length and record time to first token separately from the intervals between later tokens. Repeat with a fixed prompt and change the number of concurrent requests. Record warm-up and queueing separately so the comparison has a clear interpretation.

## In the margin

[What fits in a KV cache?](/notes/what-fits-in-a-kv-cache/) works through the memory side of this question. [From Tokens to Silicon](/artifacts/from-tokens-to-silicon/) is the illustrated guide growing alongside the lab.
