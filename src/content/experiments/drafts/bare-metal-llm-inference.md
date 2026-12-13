---
title: How much of LLM inference actually needs the conventional software stack?
description: An open investigation into the cost and responsibilities of abstraction layers between language models and GPU hardware, inspired by llm.asm.
kind: Rabbit hole
status: Open question
investigationStatus: Parked for future investigation
draft: true
slug: bare-metal-llm-inference
---

## Opening question

How much of the computational cost of LLM inference is intrinsic to the model, and how much is introduced by the abstractions through which we execute it?

Captured on 2026-12-13 after discovering [llm.asm](https://github.com/alesha-pro/llm.asm). This is a research lead, not a completed investigation.

## Why this is interesting

The model's mathematical architecture and its execution architecture are distinct. A conventional inference stack delegates memory management, GPU initialization, kernel dispatch, synchronization and other responsibilities to general-purpose software. The llm.asm project claims to implement a specialized bare-metal runtime in x86-64 NASM and native NVIDIA SASS, bypassing Linux, CUDA and the conventional NVIDIA host driver. These responsibilities do not disappear; they are relocated. Device firmware and hardware constraints remain.

Fewer abstractions do not necessarily imply faster inference. Optimized kernels, quantization, caching, speculative decoding, and workload specialization can confound comparisons. General-purpose abstractions can also improve performance through scheduling, portability and mature optimization.

## Starting leads

- [llm.asm](https://github.com/alesha-pro/llm.asm): read the README, architecture, device initialization, memory management, kernel dispatch and benchmarking code. Treat performance and portability claims as author-reported until independently verified.
- [NVIDIA CUDA binary utilities](https://docs.nvidia.com/cuda/cuda-binary-utilities/): inspect native instructions emitted by existing GPU kernels.
- [PTX ISA](https://docs.nvidia.com/cuda/parallel-thread-execution/): distinguish the virtual instruction set from architecture-specific native SASS.
- Related investigation: [kernel-to-serving bottleneck](kernel-to-serving-bottleneck.md). Connect to KernelShift and the existing inference engineering lab.

## Questions to investigate

- What is the minimal set of runtime services needed to execute a decoder on a GPU?
- Which costs arise from the model's mathematical operations, which from hardware constraints, and which from software overhead?
- When do host dispatch, synchronization and memory allocation contribute materially to the critical path?
- What do we gain and lose by replacing portable abstractions with hardware-specific implementations?
- How much of a reported speedup survives after matching model, precision, context, batch size, decoding strategy, and output quality?

## First experiments (not yet run)

- [ ] Trace a small Triton kernel through its compiler representations, PTX and SASS on the RTX 4050 using supported tooling.
- [ ] Benchmark equivalent operations in eager PyTorch, Triton and a compiled or graph-captured execution path. Separate GPU execution time from host wall-clock time, with warm-up and numerical checks.
- [ ] Compare prefill and decode across controlled context lengths and batch sizes; measure dispatch overhead and time per token without double-counting overlapping work.
- [ ] Read llm.asm's hardware-specific porting documentation and identify which responsibilities are reimplemented. Do not assume desktop Ada support implies laptop RTX 4050 compatibility.
- [ ] Only consider bare-metal experiments after checking hardware, firmware, recovery and isolation requirements. No changes to the primary laptop's boot or firmware configuration are required for the initial investigation.

## Connection to From Tokens to Silicon

Potential companion investigation for Chapters 7 (Why the GPU is waiting), 9 (Measuring inference performance), 12 (Kernels, fusion and compilation), and 15 (From inference to serving).

Keep parked until relevant foundations and baseline measurements are ready. Do not start another standalone repository or claim a reproduced bare-metal benchmark.
