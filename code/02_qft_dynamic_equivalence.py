"""Check the central mathematical identity of Bäumer et al. (2024):

   QFT_{2^n}|x> = 1/sqrt(2^n) sum_b prod_l prod_m exp(2 pi i b_l x_m / 2^{l-m}) |b>
   => O(n^2) controlled-R gates  ->  O(n) midcircuit measurements, 0 two-qubit gates.

We brute-force verify for n=1..5 that the "dynamic" operator (built from the
bit-phase expansion, R4 of outline.html) equals the ordinary QFT matrix.  Then
we reproduce the 10-qubit periodic-state test of paper Fig.2(c): four peaks
0,256,512,768 each with probability 1/4.
"""
import os
import numpy as np
from common import qft_matrix, dynamic_qft_operator, periodic_state

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
os.makedirs(OUT, exist_ok=True)


def main():
    print("=== dynamic == unitary QFT operator (brute force) ===")
    for n in range(1, 6):
        Q = qft_matrix(n)
        D = dynamic_qft_operator(n)
        print(f"n={n}: max|D-Q|={np.max(np.abs(D-Q)):.2e}  allclose={np.allclose(D,Q)}")
        assert np.allclose(D, Q)

    print("\n=== gate-count formula (Lecture 5 Eq.39) ===")
    for n in [4, 8, 10, 16, 37, 40]:
        ncr = n * (n - 1) // 2
        ntot = n * (n + 1) // 2 + n // 2
        print(f"n={n:>2}: CR(n)=n(n-1)/2={ncr:>4}, N_tot={ntot:>4} (O(n^2)) | dynamic: midmeasurements={n} (O(n)), 2q gates=0")

    print("\n=== paper Fig.2(c): n=10 periodic state, QFT -> four peaks ===")
    n = 10
    psi = periodic_state(n)
    out = qft_matrix(n) @ psi
    probs = np.abs(out) ** 2
    idx = np.argsort(-probs)[:4]
    print("top4 indices:", [int(i) for i in idx], " probs:", [float(probs[i]) for i in idx])
    print("sum top4 =", float(probs[idx].sum()))
    assert set(map(int, idx)) == {0, 256, 512, 768}
    assert np.allclose(probs[idx], [0.25] * 4)

    # random-state consistency check at n=4
    rng = np.random.default_rng(0)
    v = rng.normal(size=1 << 4) + 1j * rng.normal(size=1 << 4); v /= np.linalg.norm(v)
    print("random n=4 state: max|D v - Q v| =", float(np.max(np.abs(dynamic_qft_operator(4) @ v - qft_matrix(4) @ v))))

    np.save(os.path.join(OUT, "periodic10_probs.npy"), probs)
    print("saved results/periodic10_probs.npy")


if __name__ == "__main__":
    main()
