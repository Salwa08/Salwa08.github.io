
import torch
import csv
from pathlib import Path

torch.manual_seed(42)
torch.set_num_threads(1)

D = 128
BASE = 10000

q_ref = torch.randn(D, dtype=torch.float64)
k_ref = torch.randn(D, dtype=torch.float64)

q = q_ref.float()
k = k_ref.float()

m, n = 12, 5

OFFSETS = [
    0,
    100,
    1000,
    8192,
    32768,
    131072,
    1000000,
    10000000,
    2**24,
    100000000,
    1000000000,
]

freq64 = BASE ** (
    -torch.arange(
        0, D, 2, dtype=torch.float64
    ) / D
)

freq32 = BASE ** (
    -torch.arange(
        0, D, 2, dtype=torch.float32
    ) / D
)

STRATEGIES = [
    "native_fp32",
    "position_rounding",
    "frequency_rounding",
    "phase_rounding",
    "trig_fp32",
    "mixed_reference",
]


def compute_angles(position, strategy):

    p64 = torch.tensor(
        position, dtype=torch.float64
    )

    p32 = p64.float()

    if strategy == "native_fp32":
        return p32 * freq32

    if strategy == "position_rounding":
        return p32.double() * freq64

    if strategy == "frequency_rounding":
        return p64 * freq32.double()

    if strategy == "phase_rounding":
        return (p64 * freq64).float().double()

    if strategy == "trig_fp32":
        return (p64 * freq64).float()

    if strategy == "mixed_reference":
        return p64 * freq64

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


def score(m, n, strategy):

    q_rot = rotate(
        q, compute_angles(m, strategy)
    )

    k_rot = rotate(
        k, compute_angles(n, strategy)
    )

    return torch.dot(q_rot, k_rot).item()


reference = torch.dot(
    q_ref,
    rotate(k_ref, (n - m) * freq64)
).item()

results = []

print("PyTorch:", torch.__version__)
print("Device: CPU")
print("Seed: 42")
print("Head dimension:", D)
print("Reference score:", reference)

for strategy in STRATEGIES:

    baseline = score(m, n, strategy)

    print(f"\n--- {strategy} ---")

    print(
        f"{'Offset':>12} | "
        f"{'Shift error':>14} | "
        f"{'Ref error':>14}"
    )

    for offset in OFFSETS:

        shifted = score(
            m + offset,
            n + offset,
            strategy
        )

        shift_error = abs(
            shifted - baseline
        )

        reference_error = abs(
            shifted - reference
        )

        results.append({
            "strategy": strategy,
            "offset": offset,
            "query_position": m + offset,
            "key_position": n + offset,
            "score": shifted,
            "shift_error": shift_error,
            "reference_error": reference_error,
        })

        print(
            f"{offset:12d} | "
            f"{shift_error:14.6e} | "
            f"{reference_error:14.6e}"
        )


output_dir = Path(__file__).parent / "results"
output_dir.mkdir(exist_ok=True)

output = output_dir / "07_rope_error_sources.csv"

with output.open(
    "w", newline="", encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f, fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)

print("\nMeasurements:", len(results))
print("Results saved to:", output)
