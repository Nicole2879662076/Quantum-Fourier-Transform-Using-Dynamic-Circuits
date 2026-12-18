"""Shared routines for the AMA567 project code (Bäumer et al. 2024, QFT dynamic circuits).

Conventions follow Lecture Note 5:
  |x> has x_{n-1} ... x_0, leftmost bit = most significant.
  QFT_N |j> = 1/sqrt(N) sum_k e^{2 pi i j k / N} |k>.
"""
from __future__ import annotations
import numpy as np
import math


def bits_of(x: int, n: int):
    """Return [x_{n-1}, ..., x_0] (MSB first)."""
    return [(x >> (n - 1 - i)) & 1 for i in range(n)]


def qft_matrix(n: int, inverse: bool = False) -> np.ndarray:
    N = 1 << n
    j = np.arange(N)
    M = np.exp(2j * np.pi * np.outer(j, j) / N) / np.sqrt(N)
    return M.conj().T if inverse else M


def qft_product_amplitudes(x: int, n: int) -> np.ndarray:
    """Eq. (28) of Lecture 5, in the *unswapped* output ordering.

    Returns amplitude vector indexed by the integer b whose MSB..LSB are
    (b_1,...,b_n) in the order of the tensor factors of Eq. (28).
    """
    N = 1 << n
    out = np.zeros(N, dtype=complex)
    for b in range(N):
        bs = bits_of(b, n)                  # b_1 .. b_n = MSB..LSB
        expo = 0.0
        for l in range(1, n + 1):
            if bs[l - 1]:
                # 0.x_{l-1}...x_0 with x_m the m-th (LSB-indexed) bit of x:
                # first bit x_{l-1} gets weight 1/2 => x_m gets 2^{-(l-m)}.
                frac = sum(((x >> m) & 1) * 2.0 ** (-(l - m)) for m in range(l))
                expo += frac
        out[b] = np.exp(2j * np.pi * expo) / np.sqrt(N)
    return out


def dynamic_qft_operator(n: int) -> np.ndarray:
    """Exact operator == QFT that one obtains from the bit-phase expansion (R4).

    This is the noiseless mathematical content of the dynamic QFT+M circuit.
    For n=1..5 brute force; for larger n use qft_matrix(n) (same thing).
    """
    N = 1 << n
    U = np.zeros((N, N), dtype=complex)
    for x in range(N):
        U[:, x] = qft_product_amplitudes(x, n)
    return U


def qpe_state_before_qft(phi: float, t: int) -> np.ndarray:
    """The first-register state before the inverse QFT in QPE:
       1/sqrt(2^t) sum_k e^{2 pi i phi k} |k>.
    """
    N = 1 << t
    k = np.arange(N)
    return np.exp(2j * np.pi * phi * k) / np.sqrt(N)


def qpe_probabilities(phi: float, t: int):
    """Apply inverse QFT and return |amplitude|^2."""
    psi = qpe_state_before_qft(phi, t)
    out = qft_matrix(t, inverse=True) @ psi
    return np.abs(out) ** 2, out


def periodic_state(n: int, residue: int = 3, period: int = 4) -> np.ndarray:
    """Paper Fig.2(c): sum_{k=0}^{N/4-1} |3+4k> / sqrt(N/4), N=2^n."""
    N = 1 << n
    m = N // period
    psi = np.zeros(N, dtype=complex)
    psi[residue::period] = 1.0 / np.sqrt(m)
    return psi
