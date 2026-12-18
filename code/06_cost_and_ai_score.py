"""Cost score comparisons: lecture formula -> paper -> AI evaluator objective.

Anthropic 2026-10 evaluator uses  score = (#qubits) * (#gates)  (their phrasing:
'number of qubits used, multiplied by number of gates').
We compute this for standard unitary QFT vs dynamic QFT.
"""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "results"); os.makedirs(OUT, exist_ok=True)


def std_counts(n):
    ncr = n * (n - 1) // 2
    ntot = n * (n + 1) // 2 + n // 2   # Lecture5 Eq39: n H + n(n-1)/2 CR + floor(n/2) SWAP
    return ncr, ntot


def main():
    rows = []
    print("=== Anthropic 2026 evaluator score: S = N_qubit * N_gate ===")
    print(f"{'n':>3} {'N2q_std':>8} {'Ntot_std':>9} {'S_std':>10} {'S_dyn=n^2':>10} {'S_std/S_dyn':>12}")
    for n in [4, 8, 10, 16, 37, 40]:
        ncr, ntot = std_counts(n)
        sstd = n * ntot
        sdyn = n * n   # dynamic: n qubits, n midcircuit measurements (gate-count proxy)
        rows.append(dict(n=n, n2q_std=ncr, ntot_std=ntot, S_std=sstd, S_dyn=sdyn, ratio=sstd / sdyn))
        print(f"{n:>3} {ncr:>8} {ntot:>9} {sstd:>10} {sdyn:>10} {sstd/sdyn:>12.2f}")
    print("=> dynamic QFT: S from Theta(n^3) to Theta(n^2): ratio Theta(n).")
    print("Paper-reported AI gains (not reproduced): Anthropic 7/8 primitives improve; "
          "DeepMind quantum arithmetic 290x, parallel search 2.57x.")
    json.dump(rows, open(os.path.join(OUT, "cost_score.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
