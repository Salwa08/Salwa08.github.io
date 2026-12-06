
import itertools
import math
import csv
import torch
from pathlib import Path

S, d = 4, 8
NUM_SEEDS = 100

# Avoid unnecessary multithreading overhead
# for these very small tensors.
torch.set_num_threads(1)

PERMUTATIONS = list(
    itertools.permutations(range(S))
)

IDENTITY = tuple(range(S))

MASK = torch.triu(
    torch.ones(S, S, dtype=torch.bool),
    diagonal=1
)

TOLERANCES = {
    torch.float32: 1e-4,
    torch.float64: 1e-12,
}


def attention(x, Wq, Wk, Wv, mask=None):
    Q = x @ Wq
    K = x @ Wk
    V = x @ Wv

    scores = Q @ K.T / math.sqrt(d)

    if mask is not None:
        scores = scores.masked_fill(
            mask, float("-inf")
        )

    return torch.softmax(scores, dim=-1) @ V


def max_error(a, b):
    return (a - b).abs().max().item()


results = []

for seed in range(NUM_SEEDS):

    generator = torch.Generator()
    generator.manual_seed(seed)

    # Shared reference tensors.
    X_ref = torch.randn(
        S, d, generator=generator,
        dtype=torch.float64
    )

    weights_ref = [
        torch.randn(
            d, d, generator=generator,
            dtype=torch.float64
        )
        for _ in range(3)
    ]

    for dtype in [torch.float32, torch.float64]:

        X = X_ref.to(dtype)

        Wq, Wk, Wv = [
            w.to(dtype) for w in weights_ref
        ]

        Y = attention(X, Wq, Wk, Wv)

        Y_causal = attention(
            X, Wq, Wk, Wv, MASK
        )

        for permutation in PERMUTATIONS:

            p = torch.tensor(permutation)
            X_perm = X[p]

            mask_perm = MASK[p][:, p]

            errors = {
                "unmasked": max_error(
                    attention(X_perm, Wq, Wk, Wv),
                    Y[p]
                ),

                "fixed_mask": max_error(
                    attention(
                        X_perm, Wq, Wk, Wv, MASK
                    ),
                    Y_causal[p]
                ),

                "permuted_mask": max_error(
                    attention(
                        X_perm, Wq, Wk, Wv,
                        mask_perm
                    ),
                    Y_causal[p]
                ),
            }

            for condition, error in errors.items():

                results.append({
                    "seed": seed,
                    "dtype": str(dtype),
                    "permutation": str(permutation),
                    "identity": permutation == IDENTITY,
                    "condition": condition,
                    "error": error,
                    "tolerance": TOLERANCES[dtype],
                    "within_tolerance":
                        error <= TOLERANCES[dtype],
                })


print("PyTorch:", torch.__version__)
print("Device: CPU")
print("Seeds:", NUM_SEEDS)
print("Permutations:", len(PERMUTATIONS))
print("Total measurements:", len(results))

print("\n--- SUMMARY ---")
print("Identity permutations excluded.\n")

for dtype in [torch.float32, torch.float64]:

    print(f"\nPrecision: {dtype}")

    for condition in [
        "unmasked",
        "fixed_mask",
        "permuted_mask"
    ]:

        subset = [
            r for r in results
            if r["dtype"] == str(dtype)
            and r["condition"] == condition
            and not r["identity"]
        ]

        errors = torch.tensor(
            [r["error"] for r in subset],
            dtype=torch.float64
        )

        within = sum(
            r["within_tolerance"] for r in subset
        )

        print(f"\n{condition}")
        print(f"  Samples: {len(subset)}")
        print(f"  Minimum: {errors.min():.6e}")
        print(f"  Median:  {errors.quantile(0.5):.6e}")
        print(f"  P95:     {errors.quantile(0.95):.6e}")
        print(f"  Maximum: {errors.max():.6e}")
        print(
            f"  Within tolerance: "
            f"{within}/{len(subset)} "
            f"({100 * within / len(subset):.2f}%)"
        )


# Save all raw measurements for reproducibility.
output_dir = Path(__file__).parent / "results"
output_dir.mkdir(exist_ok=True)

output_file = output_dir / "04_attention_symmetry_sweep.csv"

with output_file.open(
    "w", newline="", encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f, fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)

print("\nResults saved to:", output_file)
