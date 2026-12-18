"""Reproduce the numerical checks in /home/wsy/1220ddl/QPE.pdf with numpy.

QPE.pdf is a Mathematica notebook for Lecture 5's QPE:
  - exact phase: t=3, phi=1/8  -> measurement outcome = 1 = 2^3*phi, p/2^t = 0.125
  - irrational case: phi = 1/sqrt(5)   (the PDF's OCR says "1/5", but its numeric
    output 0.4472136 = 1/sqrt(5) confirms the square root)
        t=6 -> argmax 29  (29/64  = 0.453125)
        t=9 -> argmax 229 (229/512 = 0.447265625)

We use the same matrices the notebook builds:
  x[j-1] = 1/2^t * Omega^(2^t * phi * (j-1))
  A[j-1,k-1] = 1/2^t * Omega^((j-1)(k-1)),  Omega = exp(2*pi*i / 2^t)
  y = ConjugateTranspose[A].x ;  b = |y|^2
The 1/2^t vs 1/sqrt(2^t) prefactors cancel in argmax; we also print normalized probs.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
os.makedirs(OUT, exist_ok=True)


def qpe_pdf_case(t: int, phi: float):
    N = 1 << t
    j = np.arange(N)                      # Mathematica indices j-1 = 0..N-1
    Omega = np.exp(2j * np.pi / N)
    x = (1.0 / N) * Omega ** (N * phi * j)                # as in QPE.pdf
    A = (1.0 / N) * Omega ** (np.outer(j, j))             # QFT matrix (1/N version)
    y = A.conj().T @ x                                     # ConjugateTranspose[A].x
    b = np.abs(y) ** 2
    p = int(np.argmax(b))
    return dict(t=t, phi=float(phi), argmax=p, p_over_2t=p / N,
                peak_prob_raw=float(b[p]), sum_b=float(b.sum()),
                top3=[int(i) for i in np.argsort(-b)[:3]])


def main():
    rows = [qpe_pdf_case(3, 1 / 8), qpe_pdf_case(6, 1 / np.sqrt(5)), qpe_pdf_case(9, 1 / np.sqrt(5))]
    print("=== QPE.pdf reproduction ===")
    for r in rows:
        print(f"t={r['t']:>2} phi={r['phi']:.9g} -> argmax={r['argmax']:>4}, "
              f"p/2^t={r['p_over_2t']:.9g}, peak_prob_raw={r['peak_prob_raw']:.4g}, "
              f"sum_b={r['sum_b']:.4g}, top3={r['top3']}")
    # expectations from the notebook
    assert rows[0]["argmax"] == 1 and abs(rows[0]["p_over_2t"] - 0.125) < 1e-12
    assert rows[1]["argmax"] == 29 and abs(rows[1]["p_over_2t"] - 29 / 64) < 1e-12
    assert rows[2]["argmax"] == 229 and abs(rows[2]["p_over_2t"] - 229 / 512) < 1e-12
    print("ALL ASSERTIONS PASSED: matches QPE.pdf (t=3 phi=1/8; t=6,9 phi=1/sqrt5)")
    json.dump(rows, open(os.path.join(OUT, "qpe_pdf_check.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
