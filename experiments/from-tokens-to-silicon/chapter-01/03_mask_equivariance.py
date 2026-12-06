
import math
import torch

torch.manual_seed(42)

S, d = 4, 8
dtype = torch.float64

X = torch.randn(S, d, dtype=dtype)

Wq = torch.randn(d, d, dtype=dtype)
Wk = torch.randn(d, d, dtype=dtype)
Wv = torch.randn(d, d, dtype=dtype)

perm = torch.tensor([2, 0, 3, 1])

# True indicates a blocked attention interaction.
mask = torch.triu(
    torch.ones(S, S, dtype=torch.bool),
    diagonal=1
)


def attention(x, mask=None):
    Q = x @ Wq
    K = x @ Wk
    V = x @ Wv

    scores = Q @ K.T / math.sqrt(d)

    if mask is not None:
        scores = scores.masked_fill(
            mask, float("-inf")
        )

    weights = torch.softmax(scores, dim=-1)

    return weights @ V


def max_error(a, b):
    return (a - b).abs().max().item()


# A: Unmasked attention
Y = attention(X)

error_unmasked = max_error(
    attention(X[perm]),
    Y[perm]
)

# B: Fixed causal mask
Y_causal = attention(X, mask)

error_fixed = max_error(
    attention(X[perm], mask),
    Y_causal[perm]
)

# C: Jointly permuted mask
mask_perm = mask[perm][:, perm]

error_permuted = max_error(
    attention(X[perm], mask_perm),
    Y_causal[perm]
)

print("PyTorch:", torch.__version__)
print("Precision:", dtype)
print("Permutation:", perm.tolist())

print("\nOriginal mask:")
print(mask.int())

print("\nPermuted mask:")
print(mask_perm.int())

print("\n--- Results ---")
print(f"Unmasked error:      {error_unmasked:.12e}")
print(f"Fixed mask error:    {error_fixed:.12e}")
print(f"Permuted mask error: {error_permuted:.12e}")

assert error_unmasked < 1e-12
assert error_fixed > 1e-12
assert error_permuted < 1e-12

print("\nAll checks passed.")
