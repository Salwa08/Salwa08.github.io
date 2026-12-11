---
title: Can different brains share a visual representation?
description: An open investigation into zero-shot cross-subject brain-to-image retrieval, privileged information and invariant representations.
kind: Rabbit hole
status: Open question
investigationStatus: Parked for future investigation
draft: true
slug: shared-neural-representations
---

## Opening question

Can a model learn a transferable representation of visual perception despite differences in how individual brains respond to the same stimulus?

Captured on 2026-12-10 from Ester Riccardi's announcement of [Zero-Shot Brain-to-Image Retrieval](https://arxiv.org/abs/2612.07192) (Riccardi et al., arXiv v1, 2026-12-04).

## Starting point: BIRD

Brain-to-Image Retrieval through Distillation (BIRD) learns from a teacher with functional localizer (fLoc) maps and fMRI responses. The student receives fMRI responses without fLoc maps. At test time it retrieves images for held-out subjects without subject-specific training or adaptation. The authors report state-of-the-art zero-shot retrieval in-domain and out-of-domain and improvements over few-shot approaches. These are reported results, not independently reproduced.

The task is retrieval from a candidate image set, not unrestricted reconstruction of arbitrary thoughts. The method still requires measured fMRI responses from the new participant.

## Questions to investigate

- Which aspects of visual representations are shared between brains, and which are subject-specific?
- Does fLoc-based privileged supervision induce transferable functional structure, or primarily improve alignment to the pretrained image representation?
- What is the contribution of anatomical alignment, scanner/domain differences, stimulus overlap and candidate-set difficulty?
- How much information is lost when the student is deprived of the functional localizer?
- Does the learned representation transfer to novel semantic categories, or primarily to new participants?
- Can analogous privileged-information distillation improve generalization across heterogeneous clients or sensors?

## Reading and experimental plan (not yet run)

- [ ] Read the paper's methodology, datasets, split definitions, loss functions, baselines, ablations and limitations.
- [ ] Verify the official project/code links and data licenses.
- [ ] Distinguish held-out subjects, held-out stimuli, held-out categories and cross-dataset generalization.
- [ ] If feasible with public, appropriately licensed data, compare a direct student baseline with a privileged-information teacher/student setup using held-out subjects. Control sample counts, preprocessing and retrieval candidate sets. Report per-subject retrieval metrics and uncertainty.
- [ ] Investigate whether a small synthetic multi-subject alignment experiment can isolate the mechanism before attempting fMRI-scale reproduction.

## Connections

- FedHealth: heterogeneous clients and generalization; not the same task or data.
- ScholarQA: embedding-based retrieval and ranking evaluation.
- Learning using privileged information: extra supervision available in training but absent at test time.
- NeuroAI: shared functional organization versus subject-specific neural codes.

Keep as an unpublished research draft; no new standalone repository or experiment commitment.

## Running notebook — 2026-12-10

Purpose: capture connections as they emerge, not finalize a research proposal. Distinguish established concepts, toy deductions and open hypotheses.

### 01 — From alignment to enrichment

- Starting intuition: differences between brains or models may be useful information rather than merely nuisance variation.
- Distinguish shared information, complementary information and noise. Agreement is not necessarily enrichment; disagreement is not necessarily useful.
- Partial information decomposition (PID): redundant, unique and synergistic information about a specified target. Multiple definitions of PID exist.
- Toy example: independent uniform bits A and B, Y = A XOR B. Neither bit alone informs Y; together they provide one bit. This is synergy, not information created from nothing.

### 02 — What is alignment?

- Specify what is preserved: coordinates, distances, local neighborhoods, topology or predictive behavior. These are different notions of alignment.
- A rotation changes coordinates but preserves Euclidean distances. More general transformations need not preserve geometry.
- Identifiability: if X = f(Z), any invertible h gives the observationally equivalent Z' = h(Z), f' = f composed with h inverse. Additional assumptions or views may narrow this ambiguity.
- Question: are we recovering a pre-existing structure up to a specified equivalence, or constructing a task-dependent common representation?

### 03 — Convergence versus diversity

- Platonic Representation Hypothesis: increasingly capable models may converge toward shared statistical structure. This is a hypothesis, not a universal theorem.
- Toy universe: independent uniformly distributed shape and color bits; model A sees shape alone, model B sees color alone. Each contains one bit; the pair contains two. Any deterministic representation computed separately from either bit and required to agree on all four possible inputs is constant (zero bits). This demonstrates a limit of exact agreement under these assumptions, not a refutation of the Platonic hypothesis.
- Joint representation can preserve both factors; common representation and joint representation need not be the same object.
- Candidate question: can representational convergence reduce useful diversity, and under what conditions does it instead help collective intelligence? Neither direction is assumed.
- Distinguish common objective, common information and common representation. A shared task cannot by itself recover information absent from an individual's inputs; joint access changes the problem.

### Reading leads

- [The Platonic Representation Hypothesis](https://arxiv.org/abs/2405.07987) — convergence across models.
- [The Incomplete Rosetta Stone Problem](https://proceedings.mlr.press/v115/gresele20a.html) — multi-view latent identifiability.
- [Quantifying & Modeling Multimodal Interactions](https://arxiv.org/abs/2302.12247) — redundancy, uniqueness and synergy.
- [Revisiting the Platonic Representation Hypothesis: An Aristotelian View](https://proceedings.mlr.press/v306/groger26a.html) — reported distinction between global similarity and local neighborhood agreement; verify methodology and conclusions when reading.

### Next thread

What changes when two agents with different observations are trained on a shared task that requires both? Compare independent inference, communication or joint inference, and training with privileged information. Ask what is identifiable, what is sufficient for the target, and which differences actually matter.

No novelty claim, empirical validation or implementation commitment yet.

### 04 — The role of a common objective

- Distinguish common objective (target/loss), common information (accessible observations), and common representation (encoding/structural equivalence).
- Fix independent fair bits S (shape) and C (color). A observes S, B observes C. Change only target Y: shape, color, XOR, or the pair (S,C).
- Optimal exact classification accuracies (A, B, joint): shape (1, 0.5, 1), color (0.5, 1, 1), XOR (0.5, 0.5, 1), pair (0.5, 0.5, 1). Complementarity is target-dependent; XOR exhibits synergy, whereas reconstructing the pair involves unique information from each source.
- Compare independent inference, joint inference/communication, and privileged-information training with independent inference. A teacher with both bits cannot improve the Bayes-optimal accuracy of a student seeing only S on fresh independent XOR examples. Distillation may improve practical learning but cannot remove irreducible test-time uncertainty.
- Chain rule: I(Y; X_A, X_B) = I(Y; X_A) + I(Y; X_B | X_A). The conditional term measures incremental target information available from B given A; it is not by itself a pure synergy measure.
- Next question: how can a joint objective encourage agents to retain information useful to their partner rather than just their own independent predictions? In XOR, the optimal local posterior is constant, so sharing only local predictions fails, while sharing the input bits succeeds.
- Reading: Huh et al., Platonic Representation Hypothesis, Section 2 preliminaries (kernel-based alignment), Section 3 (pressures toward convergence), Section 6 (limitations, distinct modality information). Liang et al., Quantifying & Modeling Multimodal Interactions, abstract and opening PID definitions (target-dependent interactions). The toy deductions are ours, not claims of empirical novelty.
