
import torch

torch.manual_seed(42)
torch.set_num_threads(1)

D = 128
BASE = 10000

q_ref = torch.randn(D, dtype=torch.float64)
k_ref = torch.randn(D, dtype=torch.float64)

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
    100000000,
    1000000000,
]


def rope(x, position, angle_dtype):
    d = x.shape[-1]

    frequencies = BASE ** (
        -torch.arange(
            0, d, 2,
            dtype=angle_dtype,
            device=x.device
        ) / d
    )

    position = torch.tensor(
        position,
        dtype=angle_dtype,
        device=x.device
    )

    angles = position * frequencies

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


STRATEGIES = [
    ("Native FP32", torch.float32, torch.float32),
    ("Mixed", torch.float32, torch.float64),
    ("Reference FP64", torch.float64, torch.float64),
]

# Reference based directly on relative displacement.
reference = torch.dot(
    q_ref,
    rope(k_ref, n - m, torch.float64)
).item()

print("PyTorch:", torch.__version__)
print("Device: CPU")
print("Head dimension:", D)
print("Seed: 42")
print("Relative displacement:", n - m)
print("Reference score:", reference)

for name, vector_dtype, angle_dtype in STRATEGIES:

    q = q_ref.to(vector_dtype)
    k = k_ref.to(vector_dtype)

    baseline = torch.dot(
        rope(q, m, angle_dtype),
        rope(k, n, angle_dtype)
    ).item()

    print(f"\n--- {name} ---")

    print(
        f"{'Offset':>12} | "
        f"{'Shift error':>14} | "
        f"{'Reference error':>16}"
    )

    for offset in OFFSETS:

        shifted = torch.dot(
            rope(q, m + offset, angle_dtype),
            rope(k, n + offset, angle_dtype)
        ).item()

        shift_error = abs(shifted - baseline)
        reference_error = abs(shifted - reference)

        print(
            f"{offset:12d} | "
            f"{shift_error:14.6e} | "
            f"{reference_error:16.6e}"
        )
