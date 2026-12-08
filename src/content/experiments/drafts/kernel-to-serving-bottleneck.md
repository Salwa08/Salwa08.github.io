---
title: When does making a GPU kernel faster stop making an LLM faster?
description: An open investigation into the gap between operator-level speedups and end-to-end inference performance.
kind: Rabbit hole
status: Open question
investigationStatus: Parked for future investigation
draft: true
slug: kernel-to-serving-bottleneck
---

## Opening question

When does making a GPU kernel faster stop making an LLM faster?

Captured on 2026-12-08 after discovering the Muse Spark Open Kernel Challenge and its winning serving submission. This is a research lead, not a completed investigation.

## Why this is interesting

A fast operator is not necessarily a fast serving system. Kernel execution, launch overhead, memory transfers, KV-cache management, scheduling, and synchronization can all contribute to the critical path. Their importance changes with workload, batch size, context length and hardware.

A first-order model is Amdahl's law:

$$
S = \frac{1}{(1-f)+f/s},
$$

where $f$ is the fraction of baseline elapsed time attributable to a target region and $s$ is that region's speedup. If the target region accounts for half of the original serial runtime, its isolated optimization cannot exceed a 2x overall speedup, even in the limit of infinite operator speed. This assumes the remainder is unchanged and that costs are additive; overlapping GPU operations, changing schedules and throughput-oriented serving require a more careful critical-path or queueing model.

## Starting leads

- [Muse Spark Open Kernel Challenge](https://openkernelchallenge.dev/): compare the operator and serving tracks and understand their evaluation protocols.
- [Paradigm challenge postmortem](https://www.paradigm.xyz/writing/muse-spark-open-kernel-challenge-conclusion): investigate the reported gap between kernel coverage and full-system performance; verify denominators and workload before quoting speedups.
- [SGLang PR #52465](https://github.com/sgl-project/sglang/pull/52465): inspect coalescing KV-cache page transfers and its effect on transfer overhead.
- [SGLang PR #52182](https://github.com/sgl-project/sglang/pull/52182): inspect the interaction of kernel, attention and serving optimizations.
- [Kernel Design Agents](https://github.com/NVlabs/kda) and [Humanize](https://github.com/humanfia/humanize): investigate the agent-assisted optimization workflow, correctness gates and reproducible experiment history.
- [Scored submissions dataset](https://huggingface.co/datasets/paradigmxyz/muse-spark-open-kernel-challenge): inspect available artifacts and benchmark metadata.

These are reading leads. Check current upstream source, licensing, exact claims and hardware compatibility before reproduction.

## Questions to investigate

- Which operations occupy the critical path during prefill versus decode?
- How does operator time fraction change with batch size, prompt length and generation length?
- When do launch overhead, synchronization, memory movement or scheduler behavior dominate?
- Can a locally faster implementation make end-to-end serving worse through workspace pressure, reduced concurrency or altered scheduling?
- When is an Amdahl-style prediction reliable, and where does it fail for overlapping or queued workloads?

## First experiments (not yet run)

- [ ] Use a small decoder or compatible small language model on the RTX 4050. Establish a fixed baseline with documented precision, context lengths, batch sizes and generation lengths.
- [ ] Profile prefill and decode separately with PyTorch profiler and CUDA events; distinguish GPU kernel duration, wall-clock latency, CPU overhead and transfers. Avoid double-counting overlapping events.
- [ ] Select one operator (e.g. a SwiGLU activation or attention operation). Compare reference and optimized implementations using numerical correctness checks, warm-up, synchronization and repeated trials.
- [ ] Measure end-to-end TTFT, time per output token, throughput, peak VRAM and latency distributions. Include cases where the isolated kernel improves but the full workload does not.
- [ ] Compare measured speedups with an Amdahl prediction using baseline critical-path fractions; document residuals and test alternative explanations.
- [ ] If results justify it, study KV-cache movement or scheduling on a supported serving runtime and produce a small reproducible upstream report or regression benchmark.

The laptop GPU is not an H200. Do not claim reproduction of Hopper-specific kernels, multi-GPU serving results or competition rankings. Start with an accessible experiment that tests the underlying systems principle.

## Connection to From Tokens to Silicon

Potential companion investigation for Chapter 12 (Kernels, fusion and compilation) and Chapter 15 (From inference to serving). It also connects to Chapter 7 (Why the GPU is waiting) and Chapter 9 (Measuring inference performance).

Keep it parked until the necessary chapters and baseline experiments are ready. No new standalone repository is required.
