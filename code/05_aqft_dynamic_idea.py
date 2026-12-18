"""Idea B from outline: combine Coppersmith's approximate QFT (AFFT_m) with dynamic circuit.

Coppersmith (1994) AFFT_m: keep only phase terms with L-m <= j+k <= L-1:
   Y_c = 1/sqrt(2^L) sum_a X_a exp(2 pi i / 2^L * sum_{j,k: L-m<=j+k<=L-1} a_j c_k 2^{j+k})
m=L is exact DFT, m=1 is Hadamard.  Error bound: phase <= 2 pi L 2^{-m}; gates ~O(Lm).
"""
import os
import numpy as np
from common import qft_matrix

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "results"); os.makedirs(OUT, exist_ok=True)


def afft_matrix(L: int, m: int):
    N = 1 << L
    M = np.zeros((N, N), dtype=complex)
    for a in range(N):
        for c in range(N):
            s = 0
            for j in range(L):
                if (a >> j) & 1:
                    for k in range(L):
                        if (c >> k) & 1 and L - m <= j + k <= L - 1:
                            s += 1 << (j + k)
            M[c, a] = np.exp(2j * np.pi * s / N) / np.sqrt(N)
    return M


def main():
    for L in [4, 5]:
        Q = qft_matrix(L)
        print(f"\n=== L={L}: AFFT_m vs exact QFT ===")
        for m in range(1, L + 1):
            A = afft_matrix(L, m)
            diff = np.max(np.abs(A - Q))
            # max phase difference on nonzero entries
            ratio = np.where(np.abs(Q) > 1e-12, A / Q, 1.0)
            maxang = np.max(np.abs(np.angle(ratio)))
            print(f"m={m}: max|AFFT-Q|={diff:.5f}, max phase angle={maxang:.5f}, "
                  f"bound 2piL2^-m={2*np.pi*L*2**(-m):.5f}, unitary={np.allclose(A.conj().T@A, np.eye(1<<L))}")
        assert np.allclose(afft_matrix(L, L), Q)

    print("\n=== combined count: AFFT_m uses O(Lm) terms vs exact O(L^2) ===")
    for L in [10, 20, 100]:
        for m in [max(1, L//4), max(1, L//2)]:
            print(f"L={L} m={m}: exact L(L-1)/2={L*(L-1)//2}, AFFT terms O(Lm)~{L*m}; after dynamic: 2q gates->0, measurements O(L)")
    print("(combine: set m = log2 L + log2(1/eps) gives phase error <= eps; total measurements ~L)")


if __name__ == "__main__":
    main()
