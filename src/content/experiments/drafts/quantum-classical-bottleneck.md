---
title: When the quantum computer has to wait for the classical one.
description: An open investigation into the classical latency, compilation and scheduling costs of hybrid quantum computation.
kind: Rabbit hole
status: Open question
investigationStatus: Parked for future investigation
draft: true
slug: quantum-classical-bottleneck
---

## Opening question

What happens when the classical computer becomes the bottleneck of a quantum computer?

More precisely: how do classical computation, communication latency and resource scheduling constrain the performance of a quantum computer that depends on classical feedback during execution?

Captured on 2026-12-08, after reading a quantum field-notes carousel covering developments reported between November 16 and December 2, 2026. This is a question to return to, not a completed investigation or a claim of quantum advantage.

## Why this is interesting

A quantum processor is part of a larger computational system. In a measurement-conditioned workflow, classical processing may lie on the critical path: measurement results must be communicated, decoded, and acted upon before a dependent operation can proceed.

A first-order, deliberately simplified latency model is

$$
T_{\mathrm{feedback}} =
T_{\mathrm{outbound}} + T_{\mathrm{queue}} +
T_{\mathrm{decode}} + T_{\mathrm{return}}.
$$

The real deadline and the possibility of overlapping stages depend on the hardware and protocol. The aim is to understand these dependencies before optimizing them.

This is a connection to inference engineering through critical-path analysis, hardware-aware compilation, scheduling, numerical tolerances, and the difference between throughput and latency. Quantum gates and classical tensor operations are not equivalent.

## Starting leads

- Quantinuum and NVIDIA: reported live GPU-assisted error decoding during a measurement-conditioned Helios run. Seven binary decisions imply 128 possible paths, not 128 paths executed simultaneously. The reported 10.79% to 0.719% logical-error result comes from a separate benchmark. [Real-time decoding of quantum kirigami (preprint)](https://arxiv.org/abs/2612.02257). Read the paper and establish the actual deadlines, code, decoder and latency measurement methodology.
- Q-CTRL: a worked example reportedly reduces the T-count of a three-qubit circuit from 832 to 226 at the same requested per-rotation tolerance. T-count is a resource proxy, not an end-to-end runtime measurement. [Fire Opal FTQC repository](https://github.com/qctrl/fo-ftqc). Check the license and available interfaces before attempting reproduction; do not assume it is fully open source.
- IBM, RIKEN and NVIDIA: a reported improved starting state for iron–sulfur cluster calculations yields a smaller energy deviation from a classical reference. This is an accuracy lead, not evidence of a speedup. Locate the November 16 IBM research overview and underlying paper.
- SAP and planqc: a reported truck-loading integration used a simulator, not a physical quantum processor. Locate the November 26 announcement and compare feasibility and runtime against classical solvers if this branch becomes relevant.

The reported numbers above are reading leads, not reproduced results. Recheck primary sources before publication.

## Questions to investigate

- Which measurement-conditioned operations require an immediate classical decision, and which can be deferred or overlapped?
- How do decoder latency, tail latency, and backlog scale with code distance, syndrome volume, error rate and decoding algorithm?
- When does offloading to a GPU help after transfer and launch overheads are included?
- How do T-count, T-depth, approximation error and magic-state production constrain resource estimates?
- Can classical scheduling, batching, pipelining or hardware-aware compilation improve the critical path without compromising correctness?

## First experiments (not yet run)

- [ ] Read the Quantinuum preprint and map the QPU–decoder–controller execution loop. Record hardware, actual feedback deadlines, and measured latency distributions if reported.
- [ ] Establish basic quantum error-correction and Clifford+T synthesis terminology.
- [ ] On a local simulator, reproduce a small circuit-synthesis comparison using accessible tools (e.g. Qiskit and the Q-CTRL interface if available). Sweep rotation angle and tolerance; record T-count, T-depth, total gate count, synthesis time and actual approximation error with a consistent metric.
- [ ] Build a synthetic syndrome-decoding benchmark with a CPU baseline and a GPU implementation if appropriate. Compare correctness and end-to-end latency (including transfers), p50/p95/p99, throughput, backlog, and deadline misses across problem sizes. Distinguish measured local timings from hypothetical QPU deadlines.
- [ ] If warranted, construct a discrete-event simulation of the hybrid feedback loop to explore resource saturation and overlapping work. Validate assumptions against the literature.

A simulator or synthetic workload can test a systems hypothesis; it cannot establish real-hardware performance or quantum advantage. No access to a physical QPU is assumed.

## Scope

Keep this separate from the published From Tokens to Silicon companion investigations. Start with reading and one small reproducible experiment rather than committing to a new framework or a large project. Resume when there is time.
