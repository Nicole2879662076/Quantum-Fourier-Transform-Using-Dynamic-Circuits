"""Extra figures for EXPERIMENT_OUTPUTS.md: gate-count curves and AFFT error curve."""
import os, importlib.util
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "results")

def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def main():
    ns = np.arange(2, 41)
    ntot = ns * (ns + 1) // 2 + ns // 2
    fig, ax = plt.subplots(figsize=(6,3.4))
    ax.plot(ns, ns*(ns-1)//2, label="standard controlled-R gates n(n-1)/2", lw=1.8)
    ax.plot(ns, ntot, label="standard total (H+CR+SWAP)", lw=1.8)
    ax.plot(ns, ns, label="dynamic midcircuit measurements n", lw=1.8)
    ax.set_yscale("log"); ax.set_xlabel("n qubits"); ax.set_ylabel("count (log)")
    ax.legend(fontsize=7); ax.set_title("Gate-count scaling: O(n²) -> O(n) midcircuit measurements")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "gate_counts_curve.png"), dpi=140); plt.close(fig)

    aq = load_module(os.path.join(HERE, "05_aqft_dynamic_idea.py"), "aqft")
    L = 5
    ms = list(range(1, L + 1)); errs = []
    from common import qft_matrix
    Q = qft_matrix(L)
    for m in ms:
        errs.append(float(np.max(np.abs(aq.afft_matrix(L, m) - Q))))
    fig, ax = plt.subplots(figsize=(5.5,3.4))
    ax.plot(ms, errs, "o-", label="max |AFFT_m - QFT| (L=5)")
    ax.plot(ms, [2*np.pi*L*2**(-m) for m in ms], "--", label="phase bound 2πL2^-m")
    ax.set_yscale("log"); ax.set_xlabel("m"); ax.set_ylabel("max abs difference")
    ax.set_title("Coppersmith AFFT_m: truncation m -> error down, cost O(Lm)")
    ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(os.path.join(OUT, "afft_error_curve.png"), dpi=140); plt.close(fig)
    print("wrote gate_counts_curve.png, afft_error_curve.png")

if __name__ == "__main__":
    main()
