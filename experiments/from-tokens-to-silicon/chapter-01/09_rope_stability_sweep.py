
import csv
from pathlib import Path

import torch

torch.set_num_threads(1)

NUM_SEEDS = 100
BASE = 10000

DIMS = [32, 64, 128]
DISTANCES = [1, 7, 128, 1024]

OFFSETS = [
    0,
    8192,
    32768,
    131072,
    1000000,
    10000000,
    100000000,
    1000000000,
]

STRATEGIES = [
    "native_fp32",
    "position_rounding",
    "frequency_rounding",
    "phase_rounding",
    "trig_fp32",
    "mixed_reference",
]


def compute_angles(position, f64, f32, strategy):

    p64 = torch.tensor(
        position, dtype=torch.float64
    )
    p32 = p64.float()

    if strategy == "native_fp32":
        return p32 * f32

    if strategy == "position_rounding":
        return p32.double() * f64

    if strategy == "frequency_rounding":
        return p64 * f32.double()

    if strategy == "phase_rounding":
        return (p64 * f64).float().double()

    if strategy == "trig_fp32":
        return (p64 * f64).float()

    if strategy == "mixed_reference":
        return p64 * f64

    raise ValueError(strategy)


def rotate(x, angles):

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


def score(q, k, m, n, f64, f32, strategy):

    q_rot = rotate(
        q,
        compute_angles(m, f64, f32, strategy)
    )

    k_rot = rotate(
        k,
        compute_angles(n, f64, f32, strategy)
    )

    return (q_rot * k_rot).sum(dim=-1)


results = []

for d in DIMS:

    queries = []
    keys = []

    for seed in range(NUM_SEEDS):

        generator = torch.Generator()
        generator.manual_seed(seed)

        queries.append(
            torch.randn(
                d,
                generator=generator,
                dtype=torch.float64
            )
        )

        keys.append(
            torch.randn(
                d,
                generator=generator,
                dtype=torch.float64
            )
        )

    Q_ref = torch.stack(queries)
    K_ref = torch.stack(keys)

    Q = Q_ref.float()
    K = K_ref.float()

    f64 = BASE ** (
        -torch.arange(
            0, d, 2, dtype=torch.float64
        ) / d
    )

    f32 = BASE ** (
        -torch.arange(
            0, d, 2, dtype=torch.float32
        ) / d
    )

    # Scale-independent normalization denominator.
    norm_product = (
        Q_ref.norm(dim=-1)
        * K_ref.norm(dim=-1)
    )

    for distance in DISTANCES:

        m = distance
        n = 0

        reference = (
            Q_ref
            * rotate(K_ref, -distance * f64)
        ).sum(dim=-1)

        for strategy in STRATEGIES:

            baseline = score(
                Q, K, m, n,
                f64, f32, strategy
            ).double()

            for offset in OFFSETS:

                measured = score(
                    Q, K,
                    m + offset,
                    n + offset,
                    f64, f32, strategy
                ).double()

                shift_error = (
                    measured - baseline
                ).abs()

                reference_error = (
                    measured - reference
                ).abs()

                normalized_error = (
                    reference_error / norm_product
                )

                for seed in range(NUM_SEEDS):

                    results.append({
                        "seed": seed,
                        "head_dim": d,
                        "relative_displacement":
                            -distance,
                        "offset": offset,
                        "strategy": strategy,
                        "score":
                            measured[seed].item(),
                        "reference":
                            reference[seed].item(),
                        "shift_error":
                            shift_error[seed].item(),
                        "reference_error":
                            reference_error[seed].item(),
                        "normalized_error":
                            normalized_error[seed].item(),
                    })

    print(f"Completed head dimension {d}")


expected = (
    NUM_SEEDS
    * len(DIMS)
    * len(DISTANCES)
    * len(OFFSETS)
    * len(STRATEGIES)
)

assert len(results) == expected

print("\nPyTorch:", torch.__version__)
print("Device: CPU")
print("Seeds:", NUM_SEEDS)
print("Measurements:", len(results))

print("\n--- AGGREGATED SUMMARY ---")
print("Normalized reference error")
print("Aggregated over seeds, dimensions and distances")

for strategy in STRATEGIES:

    print(f"\n--- {strategy} ---")

    print(
        f"{'Offset':>12} | "
        f"{'Median':>14} | "
        f"{'P95':>14} | "
        f"{'Maximum':>14}"
    )

    for offset in OFFSETS:

        errors = torch.tensor(
            [
                r["normalized_error"]
                for r in results
                if r["strategy"] == strategy
                and r["offset"] == offset
            ],
            dtype=torch.float64
        )

        assert torch.isfinite(errors).all()

        print(
            f"{offset:12d} | "
            f"{errors.quantile(0.5):14.6e} | "
            f"{errors.quantile(0.95):14.6e} | "
            f"{errors.max():14.6e}"
        )


output_dir = Path(__file__).parent / "results"
output_dir.mkdir(exist_ok=True)

output = output_dir / "09_rope_stability_sweep.csv"

with output.open(
    "w", newline="", encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f, fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)

print("\nResults saved to:", output)
print("All completeness checks passed.")
