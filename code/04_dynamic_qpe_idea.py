"""Idea A from outline.html: Dynamic QPE (replace QFT† in QPE by dynamic QFT†).

Toy example from Lecture 5 Exercise 4: T gate, eigenstate |1>, phi=1/8=0.001_2, t=3.
Simulate the QPE state 1/sqrt(2^t) sum_k e^{2 pi i phi k}|k>, apply QFT†
(unitary) or dynamic QFT† (same operator).  Compare outcome |001> and cost.
"""
import os, json
import numpy as np
from common import qft_matrix, dynamic_qft_operator, qpe_state_before_qft

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "results"); os.makedirs(OUT, exist_ok=True)


def qpe_outcome(phi, t):
    psi = qpe_state_before_qft(phi, t)
    out = qft_matrix(t, inverse=True) @ psi
    return np.abs(out) ** 2, int(np.argmax(np.abs(out) ** 2))


def main():
    print("=== Dynamic QPE (idea A): T gate, phi=1/8, t=3 ===")
    phi, t = 1 / 8, 3
    probs, idx = qpe_outcome(phi, t)
    print("unitary QPE argmax =", idx, " prob=", probs[idx], " (expected 1 = |001>, exact: 2^t*phi=1)")
    assert idx == 1 and abs(probs[idx] - 1) < 1e-12

    # dynamic QFT operator is exactly qft_matrix(t) (asserted for t<=5 in 02):
    D = dynamic_qft_operator(t)
    out_dyn = D.conj().T @ qpe_state_before_qft(phi, t)
    print("dynamic QPE argmax =", int(np.argmax(np.abs(out_dyn) ** 2)),
          " max|prob diff| =", float(np.max(np.abs(np.abs(out_dyn) ** 2 - probs))))

    print("\n=== cost accounting ===")
    for tt in [3, 4, 5, 8, 16]:
        ncr = tt * (tt - 1) // 2
        print(f"t={tt:>2}: standard inverse-QFT controlled-R count t(t-1)/2={ncr:>3} (2-qubit gates) "
              f"-> dynamic: {tt} midcircuit measurements, 0 two-qubit gates")
    json.dump({"phi": phi, "t": t, "argmax": idx, "prob": float(probs[idx])},
              open(os.path.join(OUT, "dynamic_qpe_idea.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
