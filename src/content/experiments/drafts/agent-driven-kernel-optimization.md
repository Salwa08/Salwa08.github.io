---
title: Can an autonomous coding agent discover better GPU kernels?
description: An open investigation into hardware-aware kernel optimization by coding agents under constrained compute and experiment budgets.
kind: Rabbit hole
status: Open question
investigationStatus: Parked for future investigation
draft: true
slug: agent-driven-kernel-optimization
---

## Opening question

Can an autonomous coding agent discover hardware-aware kernel optimizations that outperform manually designed implementations under a constrained compute budget?

Captured on 2026-12-08, inspired by the Muse Spark Open Kernel Challenge winning serving entry, reportedly built using Humanize and NVIDIA Kernel Design Agents (KDA). This is a research lead, not a completed investigation or a claim that agents outperform humans.

## Why this is interesting

An agent can propose implementations, run correctness tests, profile GPU execution and use the observations to refine its next candidate. The interesting question is not merely whether it can generate CUDA or Triton code, but whether structured experimental feedback helps it discover optimizations that generalize beyond a single benchmark.

## Starting leads

- [Muse Spark Open Kernel Challenge](https://openkernelchallenge.dev/): examine the kernel and serving tracks, rules and evaluation.
- [Kernel Design Agents](https://github.com/NVlabs/kda): study the agent architecture, tools, search loop and verification methodology.
- [Humanize](https://github.com/humanfia/humanize): examine agent orchestration.
- [SGLang PR #52182](https://github.com/sgl-project/sglang/pull/52182): study how competition optimizations were integrated upstream.
- [Top contestant reports](https://quesma.com/blog/open-kernel-challenge-top-50-reports/): compare methods and experimental budgets.

Verify upstream claims, licenses and hardware requirements before reproduction.

## Questions to investigate

- Does profiler feedback improve results relative to an agent receiving only correctness and timing feedback?
- How much of the gain comes from search budget, existing optimization knowledge, or hardware-specific reasoning?
- Can agents discover useful fusion, tiling, memory-access or launch-configuration strategies without overfitting to one tensor shape?
- How often do optimizations introduce numerical errors, nondeterminism, excessive memory use or regressions on held-out inputs?
- Is a locally improved kernel also beneficial to end-to-end inference?

## First experiments (not yet run)

- [ ] Select a small operation such as SwiGLU, RMSNorm or softmax, using the RTX 4050 laptop GPU and Triton or CUDA where supported.
- [ ] Establish a trusted reference and a manually optimized baseline; record hardware, software versions, numerical tolerances and benchmark shapes.
- [ ] Compare an ordinary coding agent with a structured agent that receives profiling feedback. Hold model, initial information, candidate count and wall-clock/GPU budget fixed where practical; report token usage and human effort separately.
- [ ] Require correctness checks before scoring performance. Use warm-up, synchronized repeated timing, held-out shapes and reproducible seeds where applicable.
- [ ] Measure latency distributions, speedup, memory use, correctness failure rate, time to first valid improvement and total optimization cost.
- [ ] Archive candidate histories and rejected hypotheses; repeat runs to estimate variability.
- [ ] If a reproducible improvement or regression test has upstream value, investigate a small contribution to a compatible open-source project.

Do not claim reproduction of H200-specific or multi-GPU competition results on the laptop. The proposed study tests a narrower principle on accessible hardware.

## Connections

- KernelShift: prior Triton fusion work.
- Inference Engineering Lab: GPU profiling and transformer internals.
- From Tokens to Silicon: potential future companion to Chapters 9, 12 and 15.
- Related parked investigation: [When does making a GPU kernel faster stop making an LLM faster?](kernel-to-serving-bottleneck.md).

Keep parked as an unpublished draft until the necessary baselines are ready. No new standalone repository is required.
