# Research reading list

A parking place for interesting codebases, research leads, and engineering tools. Captured 2026-12-08 from the Gittrend.io carousel. Descriptions are discovery notes, not audited implementations or reproduced benchmarks. Review the upstream README, license, and code before installing or drawing conclusions.

## Research leads — start here

### oMLX — tiered inference state

- Repository: https://github.com/jundot/omlx
- Reported features: Apple Silicon LLM serving, continuous batching, SSD-backed context caching, model residency management.
- Connects to: KV-cache investigation, inference engineering lab, browser state restoration.
- Question: When is restoring a cached prefix cheaper than recomputing it?
- Read: cache indexing, serialization, eviction, prefix matching, batching, and model residency policies; inspect issues concerning storage pressure.
- Possible experiment: compare prefill recomputation with restoring cached state from RAM or SSD across prefix lengths and reuse rates. Measure end-to-end TTFT, transfer overhead, hit rate, memory footprint, and tail latency. Include transfer to the accelerator where applicable.
- Hardware caveat: the native engine targets Apple Silicon; investigate concepts or reproduce them independently on NVIDIA hardware rather than assuming direct compatibility.

### Strata — hardware-aware local inference

- Repository: https://github.com/Niko1221/Strata
- Reported features: local LLMs on Intel, AMD, NVIDIA, and Apple hardware; memory-aware model packs.
- Connects to: inference performance modelling, hardware abstraction, memory budgeting.
- Read: backend selection, supported runtimes, model selection, memory accounting, and any CPU/GPU placement logic. Verify implementation rather than assuming every backend supports the same features.
- Possible experiment: benchmark supported configurations on the RTX 4050 against a documented baseline with the same model, quantization, prompt length and generation length. Record TTFT, decode throughput, peak VRAM and host memory.

### Flectar Mail — lightweight native applications

- Repository: https://github.com/flectar/mail
- Reported features: Rust email/calendar/contact client, offline local storage; approximately 20 MB memory claimed in the discovery post.
- Connects to the browser rabbit hole: Why does keeping a webpage accessible require keeping so much of its computational state alive?
- Read: rendering architecture (including whether and how Blitz is used), process model, local storage, and lifecycle management.
- Possible experiment: compare idle and active private memory, working set/RSS, startup time and restoration costs with a comparable browser-based or WebView client. Control mailbox size, workload and platform. Verify the definition of the reported 20 MB; do not treat idle memory as a peak or a universal result.

## Engineering tools — evaluate as needed

| Repository | Discovery description | Potential application |
| --- | --- | --- |
| [Archify](https://github.com/tt-a1i/archify) | Interactive architecture diagrams and repo diagnostics | Diagrams and codebase walkthroughs for in fieri |
| [rea](https://github.com/morluto/rea) | Agent-assisted inspection of apps, binaries and websites | Evidence-based understanding of software internals; inspect only authorized targets |
| [icm-architect](https://github.com/RinDig/icm-architect) | Folder-based agent workspaces | Context organization, filesystem-based task continuity |
| [skills](https://github.com/mattpocock/skills) | Composable engineering agent skills | Improve Codex workflows |
| [orca](https://github.com/stablyai/orca) | Coding-agent workspaces and coordination | Worker isolation, parallel tasks and diff review |
| [sculta](https://github.com/wrong-nebula/sculta) | Rust 3D modelling engine with agent interfaces | Domain-specific modelling languages and agent-driven geometry |
| [FreeCAD](https://github.com/FreeCAD/FreeCAD) | Parametric 3D modelling and Python API | CAD/BIM experiments and geometry pipelines |

## Cross-cutting question

What is the cost of keeping computational state alive, and when is it cheaper to preserve, move, evict, or reconstruct it?

- Inference: model residency, KV-cache reuse, movement, eviction, and recomputation.
- Browsers: tab lifecycle, memory budgets, suspension, eviction, restoration, task continuity.
- Agents: persistent context, workspace isolation, and recovery.
- Hybrid quantum systems: classical feedback latency and execution continuity; related but distinct from cache persistence. See [the parked quantum-classical investigation](../src/content/experiments/drafts/quantum-classical-bottleneck.md).

## Next actions

- [ ] Read oMLX architecture and identify a minimal cache restoration experiment.
- [ ] Read Strata's backend and model-memory selection code.
- [ ] Read Flectar Mail's rendering and process architecture as a browser investigation reference.
- [ ] Evaluate the remaining tools only when a concrete need arises.

Status: reading backlog only. No installation, benchmarks, or new projects committed to.
