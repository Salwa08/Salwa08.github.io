---
title: Can expert placement and caching predict MoE inference latency?
description: A parked investigation into expert co-activation, online weight caching, and analytical performance models for mixture-of-experts inference.
kind: Rabbit hole
status: Open question
investigationStatus: Parked for future investigation
draft: true
slug: moe-placement-caching-latency
---

## Opening question

Can we predict the end-to-end latency and throughput of a mixture-of-experts (MoE) model from **which experts are activated together**, **where they live across GPUs**, and **which expert weights remain cached**?

Captured on 2026-12-29 while comparing two Euro-Par 2025 papers involving Loris Marchal. This is a research lead, not a validated performance model or a completed experiment.

## Why this is interesting

MoE inference is not simply a function of parameter count or FLOPs. The router selects subsets of experts; their joint activation can create uneven work across GPUs. Expert weights may be missing from a limited fast-memory cache, requiring transfers. Meanwhile computation, communication, transfers, and concurrent requests may overlap. The best placement or cache policy depends on workload traces and hardware.

Two complementary decisions emerge:

1. **Placement:** Which GPU should host each expert, perhaps with replication, to reduce bottlenecks under observed co-activation?
2. **Caching:** Which expert weights should stay in fast memory when future requests are not known?

These are distinct from the KV cache used for attention.

## Starting papers

- **Olivier Beaumont, Raphaël Bourgouin, Maxime Darrin, Loris Marchal, Pablo Piantanida**, *Leveraging Expert Usage to Speed up LLM Inference with Expert Parallelism*, Euro-Par 2025, DOI [10.1007/978-3-031-99854-6_10](https://doi.org/10.1007/978-3-031-99854-6_10), [HAL](https://hal.science/hal-04994839). Uses nonuniform expert co-activation to inform GPU placement; reports NP-completeness and greedy strategies, with a Mixtral proof of concept. The exact mathematical objective and quantitative speedups still need to be checked against the full paper.
- **Spyros Angelopoulos, Loris Marchal, Adrien Obrecht, Bertrand Simon**, *Cache Management for Mixture-of-Experts LLMs*, Euro-Par 2025, [extended manuscript](https://arxiv.org/abs/2509.02408). Studies online caching of expert weights under layer-structured requests, including a layer-aware LRU policy (LLRU). The analysis discusses competitive ratios; fixed per-layer cache partitions can perform arbitrarily badly relative to an optimal policy in the formal model. Cache-miss improvements should not be interpreted directly as latency improvements.

## A simplified placement formulation (not quoted from the paper)

For a **top-2**, **one-copy-per-expert** toy model, let (x_{eg}=1) if expert (e) resides on GPU (g), (p_{ij}) be the probability experts (i,j) are co-activated, (m_e) their memory sizes, and (M_g) GPU memory budgets. One illustrative objective is:

$$
\min_x \sum_{i<j} p_{ij}\sum_g x_{ig}x_{jg}
\quad\text{subject to}\quad
\sum_g x_{eg}=1,\qquad \sum_e m_e x_{eg}\le M_g.
$$

This penalizes placing frequently co-activated pairs together. It is **our simplified reconstruction**, not a verified formula from the publication. Realistic formulations must handle expert replication, multiple layers, batching, cross-GPU communication, heterogeneous GPU speeds, and changing request distributions.

## A simplified caching formulation

For expert-weight requests (p_1,\ldots,p_T) and cache state (C_t) immediately before request (t), a first-order miss count is

$$
\operatorname{Misses}=\sum_{t=1}^T \mathbf 1[p_t\notin C_t].
$$

Online caching seeks low miss cost without knowing the future. The paper uses a layered paging model, studies worst-case competitive guarantees, and evaluates layer-aware policies on MoE traces. Actual cost also depends on weight size, transfer bandwidth, prefetching, overlap, and the device hierarchy.

## Candidate analytical model — hypothesis, not a result

A naive additive latency model is

$$
T \approx T_{\mathrm{attention}} + T_{\mathrm{expert}} +
T_{\mathrm{communication}} + T_{\mathrm{weight\ load}} +
T_{\mathrm{contention}}.
$$

This is only a starting decomposition. Because transfers and compute may overlap, an accurate model may need a **critical-path or discrete-event representation** rather than summing all durations. For serving, queueing, batch formation, request concurrency, and throughput–latency trade-offs also matter.

A useful question is whether a model calibrated on hardware and router traces can **rank placement/caching policies correctly**, even if its absolute latency predictions are imperfect.

## Questions to investigate

- What statistics of expert usage matter: marginal frequency, pairwise co-activation, higher-order subsets, temporal locality, or correlations across layers?
- How sensitive is placement to drift in expert activation distributions?
- When does replication reduce contention enough to justify memory cost?
- How do weight-cache misses translate to transfer stalls when prefetching and overlap are possible?
- Can a lightweight predictor of upcoming experts improve caching without costing more than it saves?
- Which terms are identifiable from measurements, and what baseline does the analytical model beat?
- How do prefill, decode, batch size, and request mix change the optimal decisions?

## First investigations (not yet run)

- [ ] Read the full placement paper; transcribe its **actual** objective, constraints, greedy algorithm, assumptions, and measured results. Do not substitute the toy equation above.
- [ ] Read Sections 4–5 of the caching manuscript and inspect its experimental artifact; reproduce miss-count comparisons on available traces if licensing and resources permit.
- [ ] Generate a small synthetic expert-request trace with controllable skew, co-activation and temporal locality; compare simple placements and LRU/layer-aware caching using **cache misses and estimated critical-path cost**, separately.
- [ ] Build a transparent simulator for expert assignment, memory limits, transfer bandwidth, GPU service time and overlapping work; test predictions against an independent trace.
- [ ] If feasible, benchmark a small MoE implementation on available hardware. Do not imply a laptop single-GPU experiment reproduces multi-GPU Mixtral results.
- [ ] Record prediction error, policy-ranking accuracy, p50/p95 latency, throughput, memory footprint, and the assumptions under which the model fails.

## Connections to existing investigations

- [Kernel-to-serving bottleneck](kernel-to-serving-bottleneck.md): local speedups do not automatically reduce end-to-end latency.
- [Research reading list](../../../../docs/research-reading-list.md): state residency, memory movement, eviction, and reconstruction.
- *From Tokens to Silicon*: Chapters 7 (GPU waiting), 9 (measuring inference performance), 12 (kernels/fusion/compilation), and 15 (serving).
- ENS Lyon / LIP ROMA and Inria TOPAL: the cited papers involve researchers from these groups, but **this is not the same as the existing Greenference internship topic**, and no internship offer or co-supervision is implied.

## Status

Parked as a rabbit hole in *in fieri.* Not a published note, executed benchmark, validated research contribution, or new standalone project. Return after the inference-performance foundations and relevant papers are read.
