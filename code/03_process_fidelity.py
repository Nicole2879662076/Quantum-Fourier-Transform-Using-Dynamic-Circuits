"""Reproduce the paper's process-fidelity formula / estimator (Eq.(1)-(2)).

Eq. (1):  F_proc(V, V~) = (1/2^n * sum_k sqrt(Pr(k | G_QFT(|psi_k><psi_k|))))^2
          |psi_k> = QFT†|k> = tensor_l R_z(-pi k /2^l, l) H^{⊗n}|0>.
Eq. (2):  unbiased estimator by sampling m random k_l (paper uses m=20, 2000 shots).

We illustrate with (a) ideal channel (F=1), (b) a toy depolarizing channel
after QFT: rho -> (1-p)rho + p I/d  ->  Pr(k)=1-p+p/d, F_proc=1-p+p/d.
This is a numerical sanity check of Eq.(1); the real IBM data are not reproduced.
"""
import os, json
import numpy as np
from common import qft_matrix

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "results"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(12345)


def probs_after_depol(k, n, p, Q):
    """Pr(k | Λ_QFT(|psi_k><psi_k|)) for depolarizing channel after QFT."""
    d = 1 << n
    # In the ideal case Q|psi_k>=|k>. With depol, diag element at k = (1-p)*1 + p/d.
    return (1 - p) + p / d


def f_proc_depol(n, p, Q):
    d = 1 << n
    return float((np.mean([np.sqrt(probs_after_depol(k, n, p, Q)) for k in range(d)])) ** 2)


def f_proc_estimate(n, p, Q, m=200, shots=2000):
    """Unbiased estimator Eq.(2): m random k_l, simulate shot counts."""
    d = 1 << n
    ks = rng.integers(0, d, size=m)
    Phat = np.array([rng.binomial(shots, probs_after_depol(int(k), n, p, Q)) / shots for k in ks])
    f_naive = (Phat.mean() ** 0.5) ** 2  # this is biased (Jensen)
    f_unb = m / (m - 1) * (Phat ** 0.5).mean() ** 2 - Phat.mean() / (m - 1)
    return float(f_unb), float(f_naive)


def main():
    print("=== process fidelity Eq.(1) on toy depolarizing channel ===")
    for n in [2, 3, 4]:
        Q = qft_matrix(n)
        for p in [0.0, 0.01, 0.05, 0.1, 0.2]:
            f = f_proc_depol(n, p, Q)
            expected = 1 - p + p / (1 << n)
            print(f"n={n} p={p:<4} F_proc(Eq1)={f:.6f}  formula 1-p+p/d={expected:.6f}")
            assert abs(f - expected) < 1e-12
    print("\n=== Eq.(2) sampling estimator vs exact (n=1, p=0.05) ===")
    Q = qft_matrix(1)
    for m in [20, 100, 500]:
        fu, fn = f_proc_estimate(1, 0.05, Q, m=m, shots=2000)
        print(f"m={m:>3}: unbiased={fu:.4f} naive={fn:.4f} exact={f_proc_depol(1,0.05,Q):.4f}")
    print("(paper: m=20 random bit strings, 2000 shots each)")
    json.dump({"note": "toy depolarizing channel only; real IBM numbers in paper", "n_values": [2,3,4]},
              open(os.path.join(OUT, "process_fidelity_demo.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
