
import math
import torch

torch.manual_seed(42)

S, d = 4, 8

# Generate one shared set of reference tensors.
X_ref = torch.randn(S, d, dtype=torch.float64)

Wq_ref = torch.randn(d, d, dtype=torch.float64)
Wk_ref = torch.randn(d, d, dtype=torch.float64)
Wv_ref = torch.randn(d, d, dtype=torch.float64)

perm = torch.tensor([2, 0, 3, 1])


def attention(x, Wq, Wk, Wv, causal=False):
    Q = x @ Wq
    K = x @ Wk
    V = x @ Wv

    scores = Q @ K.T / math.sqrt(d)

    if causal:
        mask = torch.triu(
            torch.ones(
                x.shape[0],
                x.shape[0],
                dtype=torch.bool
            ),
            diagonal=1
        )

        scores = scores.masked_fill(
            mask, float("-inf")
        )

    weights = torch.softmax(scores, dim=-1)

    return weights @ V


def run_experiment(dtype):
    X = X_ref.to(dtype)
    Wq = Wq_ref.to(dtype)
    Wk = Wk_ref.to(dtype)
    Wv = Wv_ref.to(dtype)

    for causal in [False, True]:
        Y = attention(X, Wq, Wk, Wv, causal)

        Y_perm = attention(
            X[perm], Wq, Wk, Wv, causal
        )

        error = (
            Y_perm - Y[perm]
        ).abs().max().item()

        print(
            f"{str(dtype):15} | "
            f"causal={str(causal):5} | "
            f"error={error:.12e}"
        )


print("PyTorch version:", torch.__version__)
print("Device: CPU")
print("Seed: 42")
print("Permutation:", perm.tolist())
print("-" * 65)

run_experiment(torch.float32)
run_experiment(torch.float64)
