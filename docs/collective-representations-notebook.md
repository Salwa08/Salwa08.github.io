# Research notebook — Beyond representational convergence

Date: 2026-12-14
Status: Open theoretical exploration. No experiment launched, no novelty or empirical finding claimed.

## Entry 001 — Is convergence sufficient for collective intelligence?

**Primary question:** Is convergence sufficient for collective intelligence?

- What does representational alignment mean mathematically? Which properties must be preserved: distances, neighborhoods, topology, predictive behavior, or something else?
- Does a common latent structure exist independently of our learning algorithms, or do the alignment objectives construct it?
- Under what assumptions is such a structure identifiable, and up to which equivalence class?
- Does representational agreement imply parameter agreement or mechanistic agreement? In general, these are distinct notions.
- What determines which information a JEPA preserves and discards when predicting another observation in latent space?

## Entry 002 — Beyond shared representations

**Primary question (preserved verbatim):** Once representations share a common structure, what can their remaining differences contribute to collective intelligence?

**Extended question:** Can complementary differences between representations participate in the construction of a richer shared structure?

**Counter-question:** Under what conditions do these differences introduce noise, interference or negative transfer instead of useful knowledge?

- Can differences correct shared blind spots, reveal hidden factors, improve out-of-distribution generalization, or enable predictions inaccessible to individual models?
- What should converge, and what should remain different?
- How can we distinguish coordinate symmetries, redundant information, unique information, synergistic information and irrelevant variation?
- Is diversity valuable only after convergence, or can it help discover a better common structure?
- Can excessive alignment remove task-relevant information? When does preserving diversity improve collective learning, and when does it hurt?
- Can repeated alignment, exploration and integration form a useful learning dynamic rather than convergence being the endpoint?

## Mathematical starting point

Consider an underlying state Z = (s,u,v) with views A = (s,u) and B = (s,v). Shared factor s can support agreement; u and v can be complementary. With independent binary u and v, predicting their XOR requires both views. Add nuisance variables to distinguish useful diversity from noise.

This is a thought experiment, not a model of human neural coding. A decomposition into shared, unique and noise components is a working abstraction, not an assumed identifiable decomposition. Partial Information Decomposition (PID) offers a target-dependent vocabulary for redundancy, uniqueness and synergy; different PID definitions need not agree. Alignment alone does not guarantee recovery of a true latent state.

## Reading trail

- [BIRD / shared neural representations](../src/content/experiments/drafts/shared-neural-representations.md): the starting neuroscience analogy, cross-subject retrieval and privileged-information distillation.
- [The Platonic Representation Hypothesis](https://arxiv.org/abs/2405.07987): representational convergence hypothesis.
- [The Incomplete Rosetta Stone Problem](https://proceedings.mlr.press/v115/gresele20a.html): multi-view latent identifiability.
- [Quantifying & Modeling Multimodal Interactions](https://arxiv.org/abs/2302.12247): redundancy, uniqueness and synergy.
- JEPA theory and Platonic Reasoning: examine the exact theorem assumptions, proof, empirical evidence and critiques (including local versus global alignment). The recent-paper bibliographic details discussed in chat should be verified before formal citation.

## Potential experimental connections — not commitments

- FedDRL: synchronization, assimilation, component-specific aggregation, and whether useful client-specific information is lost or transferred.
- FarmSwarm: specialized agents with complementary observations; test collective prediction or decision quality under differing environments.
- SinkShift: functional agreement versus internal mechanisms under interventions; do not assume mechanistic diversity is useful.
- Independent synthetic experiment: controlled views, known shared/private factors, nuisance noise, held-out tasks, comparable model capacity and data budgets. Contrast shared-only alignment, independent models, and shared-plus-private fusion; include noise-only and coordinate-change controls. Define collective utility before testing.

Keep this thread independent of the existing project protocols. Read and formalize first, then design falsifiable experiments if warranted. No changes to existing experiment plans or public website content are required.

## Next discussion

Start with the mathematical foundations of JEPA: what determines what a predictive latent representation retains or discards? Then examine alignment and identifiability before studying the utility of residual differences.

Append future questions, deductions, counterexamples, and evidence here; label hypotheses separately from established results.
