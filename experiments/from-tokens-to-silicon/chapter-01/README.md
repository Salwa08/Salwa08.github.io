# Attention has a symmetry problem — breaking and restoring permutation equivariance in self-attention

Experimental record for Chapter 01 of *From Tokens to Silicon*.

## Archived data

| Experiment | Raw CSV | Deterministic summary | Records |
| --- | --- | --- | ---: |
| 004 | [Attention symmetry sweep](results/04_attention_symmetry_sweep.csv) | [JSON](04_attention_symmetry_summary.json) | 14,400 |
| 007 | [RoPE error sources](results/07_rope_error_sources.csv) | [JSON](07_rope_error_sources_summary.json) | 66 |
| 008 | [RoPE cache equivalence](results/08_rope_cache_equivalence.csv) | [JSON](08_rope_cache_equivalence_summary.json) | 2,048 |
| 009 | [RoPE stability sweep](results/09_rope_stability_sweep.csv) | [JSON](09_rope_stability_sweep_summary.json) | 57,600 |
| | | Total | 74,114 |

Git preserves the original line endings of the archived CSVs so their recorded SHA-256 hashes remain valid across platforms.

The [Chapter 01 tokenizer fixture](../../../src/components/series/chapter-01/token-examples.json) was generated with `tiktoken==0.12.0`. In a Python environment with that version installed, use `tiktoken.get_encoding(name).encode(sample["text"])` for the IDs and `decode_single_token_bytes(id)` on the same encoding for each token’s bytes. The PyTorch experiments use the separate [CPU requirements](../../requirements.txt).

## Research questions and hypotheses

1. Does reordering the input rows simply reorder the output rows of unmasked self-attention? In exact arithmetic it should, provided the layer has no positional terms and applies the same projections at every position.
2. What happens when the original causal mask stays fixed? Moving the tokens changes which interactions the mask permits, so arbitrary token permutations generally break equivariance.
3. Does permuting both axes of the original mask restore the identity? The visibility relation then moves with the tokens, so it should. In floating point, deviations from the unmasked and jointly permuted identities should be small. Comparing float32 and float64 on shared reference tensors tests how sensitive those deviations are to precision.

## Mathematical identities

Let $X \in \mathbb{R}^{S \times d}$, with $Q=XW_q$, $K=XW_k$, $V=XW_v$, and $Z=QK^\top/\sqrt{d}$. Write $A(X;M)=\operatorname{softmax}_{\rm row}(Z+B_M)V$, where the additive mask $B_M$ is zero for permitted entries and $-\infty$ for blocked entries. The unmasked case uses $B_M=0$.

For a permutation matrix $P$, reindexing the input gives scores $PZP^\top$ and values $PV$. Row-wise softmax commutes with the corresponding row and column reindexing. The reordered columns cancel against the reordered rows of the values, since $P^\top P=I$. Therefore,

$$
A(PX) = P A(X), \qquad A(PX;PMP^\top) = P A(X;M).
$$

Here $PMP^\top$ denotes the boolean mask reindexed on both axes, implemented as `mask[p][:, p]`. With the original upper-triangular blocking mask $M$ held fixed, $A(PX;M)=P A(X;M)$ is generally false. The jointly reindexed mask preserves the *original* visibility graph and can look different from a triangular mask in the new row order.

## Method and environment

The CPU verification used **Python 3.12.6**, **PyTorch 2.9.1+cpu**, and **Windows 11 (AMD64)**. The sweep uses one PyTorch intra-op thread. The CSV contains measurements and configurations. The runtime versions were confirmed in a replay that reproduced the archived CSV byte for byte.

| Script | Method |
| --- | --- |
| [01_attention_symmetry.py](01_attention_symmetry.py) | At seed 42, compares unmasked attention with a fixed causal mask in float64 for permutation `[2, 0, 3, 1]`. |
| [02_attention_precision.py](02_attention_precision.py) | Generates one set of float64 reference tensors at seed 42 and casts them for a paired float32/float64 comparison of the first two conditions. |
| [03_mask_equivariance.py](03_mask_equivariance.py) | Uses the same seed and permutation in float64. Adds the jointly reindexed mask and checks the unmasked and jointly reindexed errors are below `1e-12` and the fixed-mask error is above it. |
| [04_attention_symmetry_sweep.py](04_attention_symmetry_sweep.py) | Enumerates seeds **0–99** and **all 24 permutations** at sequence length **4** and hidden dimension **8**, under two dtypes and three mask conditions. |

For each sweep seed, a CPU generator creates one standard-normal input of shape `(4, 8)` and three standard-normal projection matrices of shape `(8, 8)`, all initially in float64. The two dtypes share those references. Each comparison uses the maximum absolute elementwise difference between the recomputed output and the reordered baseline computed in the same dtype. The unmasked case uses the unmasked baseline. Both mask conditions use the original causal baseline. The sweep records a measurement as within tolerance when its absolute error is at most `1e-4` in float32 or `1e-12` in float64.

## Measured results

The seed-42 checks gave the following maximum absolute errors. The assertions in script 03 passed.

| Script | Dtype | Unmasked | Fixed mask | Jointly permuted mask |
| --- | --- | ---: | ---: | ---: |
| 01 | float64 | 1.776357e-15 | 6.109023 | — |
| 02 | float32 | 4.768372e-7 | 6.109023 | — |
| 02 | float64 | 1.776357e-15 | 6.109023 | — |
| 03 | float64 | 1.776357e-15 | 6.109023 | 4.440892e-16 |

The archived sweep has **14,400** measurements with unique keys of `(seed, dtype, permutation, condition)`. Its eight CSV columns are `seed, dtype, permutation, identity, condition, error, tolerance, within_tolerance`. Validation checks the header, the full Cartesian product, finite nonnegative errors, dtype-specific tolerances, and the two flags. All **600** identity controls had zero error. The table excludes those controls, leaving **13,800** measurements, or **2,300** per row. Median and P95 use linear interpolation, matching the sweep's printed summaries.

| Dtype | Condition | Min | Median | P95 | Max | Within tolerance |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| float32 | Unmasked | 0 | 4.768372e-7 | 9.536743e-7 | 1.907349e-6 | 2,300/2,300 |
| float32 | Fixed mask | 0 | 6.631304 | 12.309931 | 18.803818 | 26/2,300 |
| float32 | Jointly permuted mask | 0 | 2.384186e-7 | 9.536743e-7 | 1.907349e-6 | 2,300/2,300 |
| float64 | Unmasked | 0 | 8.881784e-16 | 1.776357e-15 | 3.552714e-15 | 2,300/2,300 |
| float64 | Fixed mask | 2.842171e-14 | 6.631308 | 12.309931 | 18.803818 | 2/2,300 |
| float64 | Jointly permuted mask | 0 | 8.881784e-16 | 1.776357e-15 | 3.552714e-15 | 2,300/2,300 |

For the fixed mask, **98.87%** of float32 and **99.91%** of float64 non-identity measurements exceeded their respective thresholds. The few near-zero comparisons reflect particular inputs, permutations, and tolerance choices. The structural claim concerns the identity for arbitrary inputs.

## Reproduce on Windows

From the repository root, use the verified Python launcher with the CPU build of PyTorch. The [experiment setup guide](../../README.md#cpu-setup-on-windows) also provides virtual environment commands.

```powershell
$chapter = 'experiments\from-tokens-to-silicon\chapter-01'
py -3.12 (Join-Path $chapter '01_attention_symmetry.py')
py -3.12 (Join-Path $chapter '02_attention_precision.py')
py -3.12 (Join-Path $chapter '03_mask_equivariance.py')
py -3.12 (Join-Path $chapter 'summarize_attention_symmetry.py')
```

The summarizer uses Python's standard library and regenerates the [summary JSON](04_attention_symmetry_summary.json), including the SHA-256 of its input. It exits with an error when validation fails. To replay script 04 while preserving the archived CSV, run a copy in a fresh temporary directory. The script writes its output beside that copy.

```powershell
$chapter = 'experiments\from-tokens-to-silicon\chapter-01'
$replay = Join-Path ([System.IO.Path]::GetTempPath()) ('attention-sweep-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $replay | Out-Null
Copy-Item -LiteralPath (Join-Path $chapter '04_attention_symmetry_sweep.py') -Destination $replay
py -3.12 (Join-Path $replay '04_attention_symmetry_sweep.py')
Get-FileHash -Algorithm SHA256 -LiteralPath @(
  (Join-Path $chapter 'results\04_attention_symmetry_sweep.csv')
  (Join-Path $replay 'results\04_attention_symmetry_sweep.csv')
)
```

## Limitations

This is a small, single-layer, single-head experiment with synthetic Gaussian inputs and weights. It isolates the attention operation without positional embeddings, rotary positions, residual connections, or trained model weights. Exhaustive permutations at length four and 100 seeds provide numerical evidence for this setup. The mathematical identities establish the exact-arithmetic result. Threshold counts depend on dtype, error scale, and platform. The 23 non-identity permutations for a seed reuse that seed's tensors, so the 2,300 measurements per group are correlated. The experiment measures numerical differences and does not benchmark inference performance.

## When geometry meets floating-point arithmetic

Experiments 005 through 009 investigate rotary positional embeddings (RoPE). In exact arithmetic, rotating a vector preserves its norm. For block rotations $R(p)$, the score $(R(m)q)^\top R(n)k$ equals $q^\top R(n-m)k$. Adding the same offset to both positions leaves the relative displacement unchanged. These experiments use base 10,000 and rotate adjacent coordinate pairs. [RoFormer paper](https://arxiv.org/abs/2104.09864)

All five scripts ran on Windows AMD64 with Python **3.12.6** and PyTorch **2.9.1+cpu**. Experiments 006 through 009 used one PyTorch intra-op thread. The archived CSVs for 007, 008, and 009 reproduced byte for byte. Experiments 005 and 006 emit stdout. Exact comparison for those two requires an archived baseline.

| Experiment | Method and observed result |
| --- | --- |
| [005 Geometry](05_rope_geometry.py) | Seed 42, FP64, head dimension 8, query position 12, key position 5, common shift 100. The norm, relative-score, and shift assertions passed. The largest residual was 4.44e-16. |
| [006 Precision](06_rope_precision.py) | Seed 42, head dimension 128, displacement −7. Compares native FP32, FP64 angular computation with FP32 vectors, and full FP64 across ten offsets. All 30 comparisons completed. |
| [007 Error sources](07_rope_error_sources.py) | Seed 42, head dimension 128, displacement −7, six strategies, and eleven offsets. All **66** strategy and offset pairs validated. At offset $2^{24}$, native FP32, position rounding, and phase rounding yielded absolute reference errors of 2.54, 2.56, and 0.537 respectively. |
| [008 Cache equivalence](08_rope_cache_equivalence.py) | Seed 42, head dimension 128, 1,024 decoding steps and two dtypes. Both implementations use FP64 position and frequency arithmetic. All **2,048** dtype and step pairs validated. Stored key, score, and output differences were zero at every step. Each dtype used 1,024 cached key rotations versus 524,800 recomputed rotations, a **512.5×** reduction in counted key rotations. |
| [009 Stability sweep](09_rope_stability_sweep.py) | Seeds 0–99, head dimensions 32, 64, and 128, signed displacements −1, −7, −128, and −1,024, eight offsets, and six strategies. All **57,600** configurations validated. The strategies use FP32 vectors and dot products. The relative-displacement baseline uses FP64. |

### Where the error enters

Shift error measures departure from a strategy's own offset-zero score. Reference error measures departure from the FP64 relative-displacement score. Normalized error divides reference error by the product of the original FP64 vector norms. A stable score across offsets can still differ from the reference.

Experiment 009 measured the following normalized errors at offset $10^9$, with 1,200 measurements per strategy.

| Strategy | Median | P95 | Maximum |
| --- | ---: | ---: | ---: |
| Native FP32 | 0.047985 | 0.221383 | 0.594150 |
| Position rounding | 9.109e-6 | 0.127398 | 0.264161 |
| Frequency rounding | 1.891e-8 | 4.706e-7 | 1.347e-6 |
| Phase rounding | 0.048425 | 0.219665 | 0.598594 |
| FP32 trigonometry | 0.048425 | 0.219665 | 0.598594 |
| Mixed reference | 8.403e-9 | 2.882e-8 | 5.502e-8 |

**Position rounding.** At $10^9$, adjacent FP32 positions are spaced 64 apart. Casting both positions to FP32 collapses displacements −1 and −7 in this setup. Their median normalized errors are 0.01977 and 0.06206. Displacements −128 and −1,024 retain their separation and have medians below $9\times10^{-9}$. The pooled median hides this split.

**Phase and trig precision.** Phase rounding and FP32 trigonometry share the same FP32-rounded angles and both cast the coefficients to FP32. They differ in the precision used to evaluate sine and cosine. At $10^9$ the maximum paired raw score difference was $3.815\times10^{-6}$, while their normalized-error distributions agree at the precision shown. In this comparison, rounding the angle accounts for most of the observed error.

**Frequency rounding.** Using the same rounded frequency for both positions changes the effective relative rotation. In exact arithmetic the common offset still cancels. The normalized P95 stayed near $4.7\times10^{-7}$ at large offsets. The mixed reference kept position, frequencies, angles, and trig evaluation in FP64 with FP32 vectors.

**Head dimension.** At $10^9$, native FP32 normalized P95 was 0.277, 0.203, and 0.140 for dimensions 32, 64, and 128 respectively. Each dimension uses its own frequency grid and vector draws, so that comparison is specific to this sweep.

### Reproduce and validate

The [sweep JSON](09_rope_stability_sweep_summary.json) reports counts, medians, linearly interpolated P95s, and maxima for all three error metrics. Each group contains 1,200 rows by strategy and offset, 300 when split by displacement, and 400 when split by head dimension. The [error-source JSON](07_rope_error_sources_summary.json) and [cache JSON](08_rope_cache_equivalence_summary.json) also record their input CSV hashes.

From the repository root, regenerate the JSON from the archived CSVs:

```powershell
$chapter = 'experiments\from-tokens-to-silicon\chapter-01'
py -3.12 (Join-Path $chapter 'summarize_rope_experiments.py')
```

Replay from copies so the original CSVs stay intact:

```powershell
$chapter = 'experiments\from-tokens-to-silicon\chapter-01'
$replay = Join-Path ([System.IO.Path]::GetTempPath()) ('rope-replay-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $replay | Out-Null
Get-ChildItem -Path (Join-Path $chapter '0[5-9]_*.py') | Sort-Object Name | ForEach-Object {
  Copy-Item -LiteralPath $_.FullName -Destination $replay
  py -3.12 (Join-Path $replay $_.Name)
  if ($LASTEXITCODE -ne 0) { throw "Replay failed for $($_.Name)" }
}
Get-ChildItem -LiteralPath (Join-Path $replay 'results') -Filter '*.csv' | ForEach-Object {
  $archive = Join-Path (Join-Path $chapter 'results') $_.Name
  if ((Get-FileHash -LiteralPath $_.FullName).Hash -ne (Get-FileHash -LiteralPath $archive).Hash) {
    throw "CSV differs for $($_.Name)"
  }
}
```

These are synthetic vectors, unscaled RoPE, and one CPU runtime. Several offsets are stress cases. Measurements across strategies and offsets reuse the same seed's vectors. Experiment 008 counts key rotations and provides no wall-clock timing. [PyTorch numerical accuracy notes](https://docs.pytorch.org/docs/2.9/notes/numerical_accuracy.html)
