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
