# Research experiments

This directory contains runnable Python experiments for *From Tokens to Silicon*. Astro reads the research notes from `src/content/experiments/`. Its production build and deployment use the Node toolchain.

## CPU setup on Windows

Run these commands in PowerShell from the repository root with Python 3.12 available through the Python launcher. The virtual environment is local to this repository.

```powershell
py -3.12 -m venv .\experiments\.venv
.\experiments\.venv\Scripts\python.exe -m pip install -r .\experiments\requirements.txt
.\experiments\.venv\Scripts\python.exe -c "import torch; print(torch.__version__, torch.empty(1, device='cpu').device)"
.\experiments\.venv\Scripts\python.exe .\experiments\from-tokens-to-silicon\chapter-01\01_attention_symmetry.py
```

See the [attention symmetry experiment](from-tokens-to-silicon/chapter-01/README.md) for its inputs and interpretation. The requirements file pins the direct dependency to a CPU wheel. Record the resolved package versions alongside a run.

## Reproducibility convention

- **Inputs and randomness.** Record the seed, shapes, model or input settings, and any explicit permutations or splits. For new scripts, set each RNG used by the experiment.
- **Dtype and device.** Specify both explicitly for new experiments. For older scripts, record the effective defaults. Record thread count and CPU or accelerator model for timing measurements.
- **Environment.** Record the Python and PyTorch versions, OS, and installed package versions (`python -m pip freeze` using the same interpreter). Identify the code by commit or script SHA-256.
- **Execution.** Record the working directory, full command and arguments, and exit status. Replay into a scratch directory so the published archive remains byte-for-byte verifiable.
- **Numerical comparisons.** State the metric and fix absolute and relative tolerances before collecting comparisons. Record measured errors and tolerances together. Compare across machines using tolerances, since a fixed seed does not guarantee bitwise identical results across devices or releases. [PyTorch reproducibility notes](https://docs.pytorch.org/docs/2.9/notes/randomness.html)
- **Measured results.** Label expected behavior separately from observed output. For timing, record sample count, warm-up, and summary statistics. Keep virtual environments, caches, raw logs, checkpoints, and routine generated files local. Chapter 01 includes four reviewed raw CSVs alongside their summaries.
