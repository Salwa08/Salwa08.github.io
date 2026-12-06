
import math
import csv
from pathlib import Path

import torch

torch.manual_seed(42)
torch.set_num_threads(1)

T = 1024
D = 128
BASE = 10000

# Shared reference tensors across precisions.
Q_ref = torch.randn(T, D, dtype=torch.float64)
K_ref = torch.randn(T, D, dtype=torch.float64)
V_ref = torch.randn(T, D, dtype=torch.float64)


def rope(x, positions, frequencies):

    angles = positions[..., None] * frequencies

    cos = angles.cos().to(x.dtype)
    sin = angles.sin().to(x.dtype)

    even = x[..., 0::2]
    odd = x[..., 1::2]

    return torch.stack(
        [
            even * cos - odd * sin,
            even * sin + odd * cos,
        ],
        dim=-1
    ).flatten(-2)


def attention(q, keys, values):

    scores = keys @ q / math.sqrt(D)

    weights = torch.softmax(
        scores, dim=-1
    )

    output = weights @ values

    return scores, output


def max_error(a, b):
    return (a - b).abs().max().item()


results = []

for dtype in [torch.float32, torch.float64]:

    Q = Q_ref.to(dtype)
    K = K_ref.to(dtype)
    V = V_ref.to(dtype)

    # Keep angular computation in FP64.
    frequencies = BASE ** (
        -torch.arange(
            0, D, 2, dtype=torch.float64
        ) / D
    )

    positions = torch.arange(
        T, dtype=torch.float64
    )

    # Preallocate the rotated-key cache.
    key_cache = torch.empty(
        T, D, dtype=dtype
    )

    rotations_recomputed = 0
    rotations_cached = 0

    tolerance = (
        1e-5 if dtype == torch.float32
        else 1e-12
    )

    for t in range(T):

        # Same rotated query for both strategies.
        q = rope(
            Q[t], positions[t], frequencies
        )

        # Strategy A:
        # Rotate every available key again.
        keys_recomputed = rope(
            K[:t + 1],
            positions[:t + 1],
            frequencies
        )

        rotations_recomputed += t + 1

        # Strategy B:
        # Rotate only the newly processed key.
        key_cache[t] = rope(
            K[t], positions[t], frequencies
        )

        keys_cached = key_cache[:t + 1]

        rotations_cached += 1

        scores_a, output_a = attention(
            q, keys_recomputed, V[:t + 1]
        )

        scores_b, output_b = attention(
            q, keys_cached, V[:t + 1]
        )

        key_error = max_error(
            keys_recomputed, keys_cached
        )

        score_error = max_error(
            scores_a, scores_b
        )

        output_error = max_error(
            output_a, output_b
        )

        passed = (
            key_error <= tolerance
            and score_error <= tolerance
            and output_error <= tolerance
        )

        results.append({
            "dtype": str(dtype),
            "step": t + 1,
            "key_error": key_error,
            "score_error": score_error,
            "output_error": output_error,
            "rotations_recomputed":
                rotations_recomputed,
            "rotations_cached":
                rotations_cached,
            "tolerance": tolerance,
            "passed": passed,
        })

    subset = [
        r for r in results
        if r["dtype"] == str(dtype)
    ]

    print(f"\n--- {dtype} ---")

    for metric in [
        "key_error",
        "score_error",
        "output_error"
    ]:
        maximum = max(r[metric] for r in subset)
        print(f"Max {metric}: {maximum:.12e}")

    passed_count = sum(
        r["passed"] for r in subset
    )

    print(
        f"Checks passed: {passed_count}/{T}"
    )

    print(
        "Recomputed rotations:",
        rotations_recomputed
    )

    print(
        "Cached rotations:",
        rotations_cached
    )

    print(
        "Rotation reduction:",
        rotations_recomputed / rotations_cached
    )

    assert passed_count == T


output_dir = Path(__file__).parent / "results"
output_dir.mkdir(exist_ok=True)

output_file = (
    output_dir / "08_rope_cache_equivalence.csv"
)

with output_file.open(
    "w", newline="", encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f, fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)

print("\nPyTorch:", torch.__version__)
print("Device: CPU")
print("Seed: 42")
print("Sequence length:", T)
print("Head dimension:", D)
print("Measurements:", len(results))
print("Results saved to:", output_file)

print("\nAll checks passed.")
