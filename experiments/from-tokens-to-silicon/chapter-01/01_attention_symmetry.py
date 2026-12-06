import torch
import math

torch.set_default_dtype(torch.float64)
torch.manual_seed(42)

S, d = 4, 8

X = torch.randn(S, d)

W_q = torch.randn(d, d)
W_k = torch.randn(d, d)
W_v = torch.randn(d, d)


def attention(x, causal=False):
    Q = x @ W_q
    K = x @ W_k
    V = x @ W_v

    scores = Q @ K.T / math.sqrt(d)

    if causal:
        mask = torch.triu(
            torch.ones(S, S, dtype=torch.bool),
            diagonal=1
        )
        scores = scores.masked_fill(
            mask, float("-inf")
        )

    weights = torch.softmax(scores, dim=-1)

    return weights @ V


perm = torch.tensor([2, 0, 3, 1])

# Experiment A: ordinary attention
Y = attention(X)
Y_permuted = attention(X[perm])

error = (
    Y_permuted - Y[perm]
).abs().max().item()

print("Unmasked attention error:", error)

# Experiment B: causal attention
Y_causal = attention(X, causal=True)
Y_causal_permuted = attention(
    X[perm], causal=True
)

causal_error = (
    Y_causal_permuted - Y_causal[perm]
).abs().max().item()

print("Causal attention error:", causal_error)

