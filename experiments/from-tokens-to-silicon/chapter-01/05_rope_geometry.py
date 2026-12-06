
import torch

torch.manual_seed(42)

D = 8
BASE = 10000
DTYPE = torch.float64

q = torch.randn(D, dtype=DTYPE)
k = torch.randn(D, dtype=DTYPE)


def rope(x, position, base=BASE):
    d = x.shape[-1]

    assert d % 2 == 0

    # One frequency per coordinate pair.
    frequencies = base ** (
        -torch.arange(
            0, d, 2, dtype=x.dtype,
            device=x.device
        ) / d
    )

    angles = position * frequencies

    cos = torch.cos(angles)
    sin = torch.sin(angles)

    # Split into even and odd coordinates.
    x_even = x[..., 0::2]
    x_odd = x[..., 1::2]

    # Apply two-dimensional rotations.
    rotated_even = x_even * cos - x_odd * sin
    rotated_odd = x_even * sin + x_odd * cos

    return torch.stack(
        [rotated_even, rotated_odd],
        dim=-1
    ).flatten(-2)


m = 12
n = 5
c = 100

q_rotated = rope(q, m)
k_rotated = rope(k, n)

# H1: Norm preservation.
norm_error_q = abs(
    q.norm().item()
    - q_rotated.norm().item()
)

norm_error_k = abs(
    k.norm().item()
    - k_rotated.norm().item()
)

# H2: Relative-position identity.
absolute_score = torch.dot(
    q_rotated, k_rotated
)

relative_score = torch.dot(
    q, rope(k, n - m)
)

relative_error = abs(
    absolute_score.item()
    - relative_score.item()
)

# H3: Joint position-shift invariance.
shifted_score = torch.dot(
    rope(q, m + c),
    rope(k, n + c)
)

shift_error = abs(
    absolute_score.item()
    - shifted_score.item()
)

print("PyTorch:", torch.__version__)
print("Device:", q.device)
print("Precision:", q.dtype)
print("Head dimension:", D)
print("RoPE base:", BASE)
print("Seed: 42")

print("\n--- Positions ---")
print("Query position:", m)
print("Key position:", n)
print("Relative position:", n - m)
print("Joint shift:", c)

print("\n--- Dot products ---")
print("Absolute score:", absolute_score.item())
print("Relative score:", relative_score.item())
print("Shifted score:", shifted_score.item())

print("\n--- Errors ---")
print(f"Query norm error: {norm_error_q:.12e}")
print(f"Key norm error:   {norm_error_k:.12e}")
print(f"Relative error:   {relative_error:.12e}")
print(f"Shift error:      {shift_error:.12e}")

TOLERANCE = 1e-12

assert norm_error_q < TOLERANCE
assert norm_error_k < TOLERANCE
assert relative_error < TOLERANCE
assert shift_error < TOLERANCE

print("\nAll checks passed.")
