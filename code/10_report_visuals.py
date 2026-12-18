"""Extra visual assets for the AMA567 final report (HTML + LaTeX).

Outputs
-------
project/figures/*.png   (embedded as base64 into project/report.html)
report/figures/*.pdf    (vector figures for the LaTeX manuscript)
code/results/visual_assets.json  (all numbers plotted here)

Everything is computed locally with numpy; the only external numbers are the
paper-reported hardware values (layer A), which are quoted, never simulated.
"""
from __future__ import annotations

import importlib.util
import json
import os
import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PNG_DIR = os.path.join(ROOT, "project", "figures")
PDF_DIR = os.path.join(ROOT, "report", "figures")
RES_DIR = os.path.join(HERE, "results")
for d in (PNG_DIR, PDF_DIR, RES_DIR):
    os.makedirs(d, exist_ok=True)

from common import qft_matrix, dynamic_qft_operator, periodic_state, qpe_state_before_qft, bits_of

# ----------------------------------------------------------------------------
# global style
# ----------------------------------------------------------------------------
C_STD, C_DYN, C_ACC, C_TEAL, C_ROSE, C_SLATE = "#64748b", "#4338ca", "#b45309", "#0d9488", "#be123c", "#1e293b"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#64748b",
    "axes.labelcolor": C_SLATE,
    "text.color": C_SLATE,
    "xtick.color": "#475569",
    "ytick.color": "#475569",
    "axes.grid": True,
    "grid.alpha": 0.22,
    "grid.linestyle": "--",
    "legend.frameon": False,
    "legend.fontsize": 8.5,
    "savefig.dpi": 170,
    "savefig.bbox": "tight",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

ASSETS = {}


def save(fig, name: str):
    fig.savefig(os.path.join(PNG_DIR, name + ".png"))
    fig.savefig(os.path.join(PDF_DIR, name + ".pdf"))
    plt.close(fig)
    print("  saved", name)


# ----------------------------------------------------------------------------
# 1. circuit schematic: unitary QFT+M vs dynamic QFT+M
# ----------------------------------------------------------------------------
def _dbl_line(ax, xs, ys, color="#b45309", lw=1.6):
    """double classical wire through the polyline (xs[i], ys[i])."""
    for off in (-0.035, 0.035):
        ax.plot(list(xs), [y + off for y in ys], color=color, lw=lw, solid_capstyle="butt", zorder=2)


def _meter(ax, x, y, w=0.62, h=0.46, color=C_SLATE):
    """measurement box with a dial arc."""
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor="white", edgecolor=color, lw=1.3, zorder=4))
    arc = matplotlib.patches.Arc((x, y - h * 0.18), w * 0.62, h * 0.78, theta1=15, theta2=165, color=color, lw=1.2, zorder=5)
    ax.add_patch(arc)
    ax.plot([x, x + w * 0.19], [y - h * 0.18, y + h * 0.16], color=color, lw=1.1, zorder=5)


def _gate_box(ax, x, y, label, w=0.62, h=0.46, fc="#eef2ff", ec="#4338ca", tc=C_SLATE, fs=9.5):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=fc, edgecolor=ec, lw=1.2, zorder=4))
    ax.text(x, y, label, ha="center", va="center", fontsize=fs, color=tc, zorder=5, fontweight="bold")


def _rbox(ax, x, y, label, w=0.86, h=0.42, fc="#fffbeb", ec="#b45309", fs=8.5):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.07",
                                facecolor=fc, edgecolor=ec, lw=1.2, zorder=5))
    ax.text(x, y, label, ha="center", va="center", fontsize=fs, color="#78350f", zorder=6, fontweight="bold")


def fig_circuit():
    fig, ax = plt.subplots(figsize=(13.2, 7.6))
    ax.set_xlim(0, 15.2)
    ax.set_ylim(0, 11.3)
    ax.axis("off")
    ax.grid(False)

    # ======================= panel (a) unitary =======================
    ya = [8.6, 7.5, 6.4, 5.3]
    x0, x1 = 0.6, 14.4
    ax.text(x0, 10.28, "(a)  Standard unitary QFT + measurement  —  O(n²) two-qubit gates, all-to-all connectivity",
            fontsize=11.5, fontweight="bold", va="center", color=C_SLATE)
    for i, y in enumerate(ya):
        ax.plot([x0, x1], [y, y], color=C_SLATE, lw=1.4, zorder=1)
        ax.text(x0 - 0.08, y, f"|q{i}⟩", ha="right", va="center", fontsize=9.5, color="#475569")

    # H layer
    for y in ya:
        _gate_box(ax, 1.55, y, "H")
    # six controlled-R gates, one column each: (upper, lower, k)
    cr = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (1, 2, 2), (1, 3, 3), (2, 3, 2)]
    xs = [2.75, 3.85, 4.95, 6.05, 7.15, 8.25]
    for (u, v, k), x in zip(cr, xs):
        yu, yv = ya[u], ya[v]
        ax.plot([x, x], [yv, yu], color=C_DYN, lw=1.4, zorder=2)
        ax.add_patch(Circle((x, yu), 0.085, color=C_DYN, zorder=5))
        _gate_box(ax, x, yv, f"R$_{k}$", fc="#ffffff", ec=C_DYN, fs=9)
    # final measurement layer
    for y in ya:
        _meter(ax, 9.75, y)
    for y in ya:
        _dbl_line(ax, [10.06, 12.5], [y, y])
    ax.plot([12.5, 12.5], [ya[-1], ya[0]], color="#b45309", lw=1.6, zorder=2)
    ax.plot([12.5, 13.3], [(ya[0] + ya[-1]) / 2, (ya[0] + ya[-1]) / 2], color="#b45309", lw=1.6, zorder=2)
    ax.text(13.45, (ya[0] + ya[-1]) / 2, "classical\noutcome", va="center", ha="left", fontsize=8.5, color="#92400e")

    ax.text(x0, 4.62,
            "n = 4 example:  n(n−1)/2 = 6 two-qubit controlled-phase gates  ·  n(n+1)/2 + ⌊n/2⌋ = 12 total gates  ·  depth O(n)  ·  needs every pair connected",
            fontsize=8.8, color="#475569", va="center")

    # ======================= panel (b) dynamic =======================
    yb = [3.75, 2.80, 1.85, 0.90]
    ax.plot([x0, x1], [4.72, 4.72], color="#cbd5e1", lw=1.0)
    ax.text(x0, 4.36, "(b)  Dynamic QFT + measurement  —  n midcircuit measurements, 0 two-qubit gates, no connectivity constraint",
            fontsize=11.5, fontweight="bold", va="center", color=C_SLATE)
    for i, y in enumerate(yb):
        ax.plot([x0, x1], [y, y], color=C_SLATE, lw=1.4, zorder=1)
        ax.text(x0 - 0.08, y, f"|q{i}⟩", ha="right", va="center", fontsize=9.5, color="#475569")

    # staircase: wire i is H -> measure -> classical fan-out to wires j > i
    hx = [1.45, 4.75, 8.05, 11.35]          # H position per wire
    mx = [2.45, 5.75, 9.05, 12.35]          # meter position per wire
    branch_dx = 0.55
    for i in range(4):
        y = yb[i]
        _gate_box(ax, hx[i], y, "H")
        _meter(ax, mx[i], y)
        if i < 3:
            xb = mx[i] + 0.31 + branch_dx
            _dbl_line(ax, [mx[i] + 0.31, xb], [y, y])
            # vertical classical bus down to lower wires
            ax.plot([xb, xb], [yb[i + 1], y], color="#b45309", lw=1.6, zorder=2)
            for j in range(i + 1, 4):
                # arrow from bus into R box on wire j
                _rbox(ax, xb + 0.62, yb[j], f"R$_{{k}}^{{b_{i + 1}}}$", w=0.98)
                ax.plot([xb, xb + 0.13], [yb[j], yb[j]], color="#b45309", lw=1.4, zorder=2)
        # classical outcome line to the right
        _dbl_line(ax, [mx[i] + 0.31, x1], [y, y], lw=1.2)

    ax.text(x0, 0.12,
            "Each measured bit b$_l$ is broadcast (semiclassical fan-out) to classically conditioned single-qubit phases on still-unmeasured qubits  ·  total feed-forward rotations n(n−1)/2, "
            "each a virtual-Z / single-qubit phase  ·  n = 4: 4 midcircuit measurements",
            fontsize=8.8, color="#475569", va="center")

    # legend line
    yl = 10.95
    ax.plot([x0, x0 + 0.5], [yl, yl], color=C_SLATE, lw=1.4)
    ax.text(x0 + 0.58, yl, "quantum wire", fontsize=8.3, va="center")
    _dbl_line(ax, [x0 + 2.45, x0 + 2.95], [yl, yl])
    ax.text(x0 + 3.03, yl, "classical wire / feed-forward", fontsize=8.3, va="center", color="#92400e")
    _gate_box(ax, x0 + 6.35, yl, "H", w=0.5, h=0.36, fs=8.5)
    ax.text(x0 + 6.68, yl, "Hadamard", fontsize=8.3, va="center")
    _meter(ax, x0 + 8.15, yl, w=0.5, h=0.36)
    ax.text(x0 + 8.5, yl, "Z-basis measurement", fontsize=8.3, va="center")

    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    save(fig, "fig01_circuit")


# ----------------------------------------------------------------------------
# 2. derivation pipeline (schematic) + numeric equivalence check
# ----------------------------------------------------------------------------
def fig_derivation():
    fig, ax = plt.subplots(figsize=(13.0, 4.3))
    ax.set_xlim(0, 13.98)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    ax.grid(False)

    steps = [
        ("1 · Product form", "QFT$_{2^n}|x\\rangle$ =\n$\\bigotimes_{l=1}^{n} \\frac{|0\\rangle + e^{2\\pi i\\,0.x_{l-1}\\cdots x_0}|1\\rangle}{\\sqrt{2}}$",
         "Lecture 5, Eq. 28\nbinary fraction 0.x…"),
        ("2 · CR$_k$ symmetry", "$\\langle c,t|CR_k|c,t\\rangle = e^{2\\pi i\\,ct/2^k}$\n$CR_k^{c\\to t} = CR_k^{t\\to c}$",
         "diag(1,1,1,e$^{2\\pi i/2^k}$)\ncontrol ↔ target swap"),
        ("3 · Deferred measurement", "$CU = \\sum_b |b\\rangle\\langle b|_c \\otimes U^b$\nmeasure c → feed-forward U$^b$",
         "converse of principle\nof deferred measurement"),
        ("4 · Bit-by-bit expansion", "$\\prod_{l}\\prod_{m<l} e^{2\\pi i\\, b_l x_m/2^{l-m}}$\n= single-qubit $R_{l-m}^{b_l}$",
         "measure b$_l$ → phase\non qubit m < l"),
    ]
    x = 0.15
    w, h, y = 3.1, 2.75, 1.05
    for i, (title, formula, note) in enumerate(steps):
        fc, ec = ("#eef2ff", "#4338ca") if i % 2 == 0 else ("#f0fdfa", "#0d9488")
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.16",
                                    facecolor=fc, edgecolor=ec, lw=1.5))
        ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="center", fontsize=11, fontweight="bold", color=ec)
        ax.text(x + w / 2, y + h / 2 + 0.08, formula, ha="center", va="center", fontsize=9.6, color=C_SLATE, linespacing=1.45)
        ax.text(x + w / 2, y + 0.33, note, ha="center", va="center", fontsize=8.1, color="#64748b", linespacing=1.25)
        if i < 3:
            ax.add_patch(FancyArrowPatch((x + w + 0.03, y + h / 2), (x + w + 0.36, y + h / 2),
                                         arrowstyle="-|>", mutation_scale=14, lw=1.8, color="#475569"))
        x += w + 0.42

    ax.text(6.99, 3.95,
            "QFT+M  →  dynamic circuit:   n(n−1)/2 two-qubit gates  →  n midcircuit measurements (0 two-qubit gates, no connectivity)",
            ha="center", va="center", fontsize=10.5, fontweight="bold", color=C_DYN)
    ax.text(6.99, 0.48,
            "exact when the measurement immediately follows the QFT (QFT+M subroutine of QPE / Shor)  ·  original idea: Griffiths & Niu, PRL 76, 3228 (1996)",
            ha="center", va="center", fontsize=8.4, color="#64748b")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    save(fig, "fig02_derivation")


def fig_equivalence():
    # residuals from brute force n=1..5
    ns, res = [], []
    for n in range(1, 6):
        D = dynamic_qft_operator(n)
        Q = qft_matrix(n)
        ns.append(n)
        res.append(float(np.max(np.abs(D - Q))))
    ASSETS["equiv_residual"] = {"n": ns, "max_abs_diff": res}

    ns_all = np.arange(2, 41)
    ncr = ns_all * (ns_all - 1) // 2
    ntot = ns_all * (ns_all + 1) // 2 + ns_all // 2

    fig, axes = plt.subplots(1, 2, figsize=(12.8, 3.9), gridspec_kw={"width_ratios": [1.45, 1]})

    ax = axes[0]
    ax.plot(ns_all, ntot, color=C_STD, lw=2.2, label="standard total  n(n+1)/2 + ⌊n/2⌋ = O(n²)")
    ax.plot(ns_all, ncr, color=C_DYN, lw=2.2, ls="--", label="of which controlled-R  n(n−1)/2")
    ax.plot(ns_all, ns_all, color=C_TEAL, lw=2.4, label="dynamic midcircuit measurements  n = O(n)")
    ax.set_yscale("log")
    ax.set_xlabel("number of qubits n")
    ax.set_ylabel("count (log scale)")
    ax.set_title("(a) Resource scaling: O(n²) two-qubit gates → O(n) measurements")
    ax.set_xlim(2, 40)
    for nn, txt, col, dy in [(16, "n=16: 120 → 0 two-qubit gates", C_DYN, 1.45), (40, "n=40: 780 → 0", C_DYN, 1.45)]:
        val = nn * (nn - 1) // 2
        ax.annotate(txt, xy=(nn, val), xytext=(nn - 15.5, val * dy), fontsize=8.3, color=col,
                    arrowprops=dict(arrowstyle="->", color=col, lw=1.0))
    ax.annotate("", xy=(40, 40), xytext=(16, 16 + 40), arrowprops=dict(arrowstyle="->", color=C_TEAL, lw=1.1))
    ax.text(24.5, 12, "dynamic = n", color=C_TEAL, fontsize=8.6, fontweight="bold")
    ax.legend(loc="upper left", fontsize=8.2)

    ax = axes[1]
    ax.bar(ns, [max(r, 1e-17) for r in res], color=C_TEAL, width=0.55, zorder=3)
    ax.set_yscale("log")
    ax.set_ylim(1e-17, 1e-13)
    ax.set_xticks(ns)
    ax.set_xlabel("number of qubits n")
    ax.set_ylabel("max |D − Q|  (machine precision)")
    ax.set_title("(b) Brute-force operator check: dynamic ≡ QFT")
    for nn, r in zip(ns, res):
        ax.text(nn, max(r, 1e-17) * 1.6, f"{r:.1e}" if r > 0 else "0", ha="center", fontsize=7.4, color="#0f766e")
    ax.axhline(1e-15, color="#94a3b8", ls=":", lw=1)
    ax.text(1.1, 1.3e-15, "double-precision round-off ≈ 10⁻¹⁵", fontsize=7.4, color="#64748b", va="bottom")

    fig.tight_layout()
    save(fig, "fig03_equivalence")
    return ns, res


# ----------------------------------------------------------------------------
# 3. process fidelity: exact curve + Monte-Carlo estimator
# ----------------------------------------------------------------------------
def fig_fidelity():
    rng = np.random.default_rng(20261219)
    ps = np.linspace(0, 0.25, 51)
    fig, axes = plt.subplots(1, 3, figsize=(14.2, 3.9))

    # (a) exact Eq.(1)
    ax = axes[0]
    for n, col, mk in [(2, C_DYN, "o"), (3, C_TEAL, "s"), (4, C_ACC, "^")]:
        d = 1 << n
        f = 1 - ps + ps / d
        ax.plot(ps * 100, f, color=col, lw=2, label=f"n = {n}  (d = {d})")
        ax.plot(ps[::10] * 100, f[::10], mk, color=col, ms=4.5)
    ax.set_xlabel("depolarizing error p (%)")
    ax.set_ylabel("exact F$_{proc}$ = 1 − p + p/d")
    ax.set_title("(a) Eq. (1) on a toy depolarizing channel")
    ax.legend(loc="lower left", fontsize=8)
    ASSETS["fidelity_exact"] = {"n": [2, 3, 4], "p": [0.0, 0.01, 0.05, 0.1, 0.2],
                               "F": [[float(1 - p + p / (1 << n)) for p in [0.0, 0.01, 0.05, 0.1, 0.2]] for n in (2, 3, 4)]}

    # (b)(c) Monte-Carlo of the estimator (Eq. 2), n=1, p=0.05, 2000 shots
    n, p, shots, reps = 1, 0.05, 2000, 3000
    d = 1 << n
    q = 1 - p + p / d            # Pr(k | channel) — identical for all k
    exact = 1 - p + p / d
    ms = [20, 100, 500]
    unbiased, naive = {}, {}
    for m in ms:
        P = rng.binomial(shots, q, size=(reps, m)) / shots
        sq = np.sqrt(P)
        fu = m / (m - 1) * sq.mean(axis=1) ** 2 - P.mean(axis=1) / (m - 1)
        fn = sq.mean(axis=1) ** 2
        unbiased[m], naive[m] = fu, fn
        ASSETS.setdefault("fidelity_estimator", {})[str(m)] = {
            "exact": exact, "shots": shots, "reps": reps,
            "unbiased_mean": float(fu.mean()), "unbiased_sd": float(fu.std()),
            "naive_mean": float(fn.mean()), "naive_sd": float(fn.std()),
        }

    ax = axes[1]
    data = [unbiased[m] for m in ms]
    bp = ax.boxplot(data, labels=[f"m = {m}" for m in ms], widths=0.5, patch_artist=True,
                    showfliers=False, medianprops=dict(color=C_SLATE, lw=1.4))
    for patch, col in zip(bp["boxes"], ["#c7d2fe", "#a5b4fc", "#818cf8"]):
        patch.set_facecolor(col); patch.set_edgecolor(C_DYN)
    for w in bp["whiskers"] + bp["caps"]:
        w.set_color(C_DYN)
    ax.axhline(exact, color=C_ROSE, lw=1.6, ls="--")
    ax.text(3.48, exact, f"exact\n{exact:.4f}", color=C_ROSE, fontsize=7.8, va="center")
    ax.set_ylabel("unbiased estimator  F̂$_{proc}$  (Eq. 2)")
    ax.set_xlabel("number of random initial states m")
    ax.set_title("(b) Estimator distribution (n=1, p=0.05, 2000 shots)")
    ax.set_ylim(0.970, 0.981)
    for i, m in enumerate(ms, start=1):
        b = ASSETS["fidelity_estimator"][str(m)]
        ax.text(i, 0.9804, f"mean {b['unbiased_mean']:.4f}\nsd {b['unbiased_sd']*1e3:.2f}×10⁻³",
                ha="center", va="top", fontsize=6.9, color="#475569")

    ax = axes[2]
    mm = np.array(ms)
    ub_sd = np.array([unbiased[m].std() for m in ms])
    nv_sd = np.array([naive[m].std() for m in ms])
    bias_ub = np.array([unbiased[m].mean() - exact for m in ms])
    bias_nv = np.array([naive[m].mean() - exact for m in ms])
    ax.loglog(mm, ub_sd * 1e3, "o-", color=C_DYN, lw=2, ms=6, label="unbiased Eq. (2):  sd")
    ax.loglog(mm, nv_sd * 1e3, "s--", color=C_ACC, lw=1.6, ms=5, label="naive (mean √P)²:  sd")
    ref = ub_sd[0] * 1e3 * np.sqrt(ms[0] / mm)
    ax.loglog(mm, ref, ":", color="#94a3b8", lw=1.6, label="∝ 1/√m reference")
    ax.set_xticks(ms); ax.set_xticklabels([str(m) for m in ms])
    ax.minorticks_off()
    ax.set_xlabel("number of random initial states m")
    ax.set_ylabel("standard deviation × 10³")
    ax.set_title("(c) Uncertainty scales as 1/√m; bias is negligible")
    ax.text(0.04, 0.06, f"|bias| ≤ {max(np.max(np.abs(bias_ub)), np.max(np.abs(bias_nv)))*1e6:.2f}×10⁻⁶\n(sd is {ub_sd[0]*1e3:.2f}×10⁻³ at m = 20)",
            transform=ax.transAxes, fontsize=7.8, color="#475569",
            bbox=dict(boxstyle="round,pad=0.3", fc="#f8fafc", ec="#cbd5e1"))
    ax.legend(loc="upper right", fontsize=7.6)

    fig.tight_layout()
    save(fig, "fig04_fidelity")


# ----------------------------------------------------------------------------
# 4. paper-reported hardware results (layer A) + ideal reference (layer B)
# ----------------------------------------------------------------------------
def fig_hardware():
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 3.9), gridspec_kw={"width_ratios": [1, 1.25]})

    ax = axes[0]
    labels = ["ideal (B)\nnoiseless", "dynamic\n(A, paper)", "unitary\n(A, paper)"]
    vals = [1.00, 0.88, 0.06]
    cols = [C_TEAL, C_DYN, C_STD]
    bars = ax.bar(labels, vals, color=cols, width=0.56, zorder=3)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.025, f"{v:.2f}", ha="center", fontsize=9.5, fontweight="bold")
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("process fidelity F$_{proc}$ at n = 10")
    ax.set_title("(a) n = 10: dynamic vs unitary (with DD)")
    ax.annotate("hardware gap\n≈ 0.12", xy=(1, 0.89), xytext=(1.42, 0.55), fontsize=8, color="#475569",
                ha="center", arrowprops=dict(arrowstyle="->", color="#94a3b8"))
    ax.annotate("hardware gap\n≈ 0.94", xy=(2, 0.07), xytext=(2.0, 0.30), fontsize=8, color="#475569",
                ha="center", arrowprops=dict(arrowstyle="->", color="#94a3b8"))

    ax = axes[1]
    names = ["dynamic QFT+M\nF$_{proc}$ > 50%", "dynamic QFT+M\nF$_{proc}$ > 1%", "unitary + DD\nF$_{proc}$ > 1%", "dynamic (suppl.)\nresult prob. = 100%"]
    nvals = [16, 37, 11, 38]
    cols2 = [C_DYN, C_DYN, C_STD, C_TEAL]
    ypos = np.arange(len(names))[::-1]
    bars = ax.barh(ypos, nvals, color=cols2, height=0.56, zorder=3)
    for y, v in zip(ypos, nvals):
        ax.text(v + 0.6, y, f"{v} qubits", va="center", fontsize=9, fontweight="bold")
    ax.set_yticks(ypos); ax.set_yticklabels(names, fontsize=8.4)
    ax.set_xlim(0, 46)
    ax.set_xlabel("largest n (qubits) meeting the criterion")
    ax.set_title("(b) Paper-reported thresholds on ibm_kyiv (layer A, quoted only)")
    ax.grid(axis="y", visible=False)

    fig.tight_layout()
    save(fig, "fig05_hardware")


# ----------------------------------------------------------------------------
# 5. dynamic QFT circuit-level simulation + n=10 periodic state spectrum
# ----------------------------------------------------------------------------
def _h_gate(state: np.ndarray, n: int, q: int) -> np.ndarray:
    """Apply H on qubit q (integer bit q, LSB = 0) of an n-qubit statevector."""
    s = state.reshape([2] * n)          # axis 0 = MSB (qubit n-1), axis n-1 = qubit 0
    axis = n - 1 - q
    s = np.moveaxis(s, axis, 0)
    sh = s.shape
    s2 = s.reshape(2, -1)
    new = np.empty_like(s2)
    new[0] = (s2[0] + s2[1]) / np.sqrt(2)
    new[1] = (s2[0] - s2[1]) / np.sqrt(2)
    return np.moveaxis(new.reshape(sh), 0, axis).reshape(-1)


def _phase_gate(state: np.ndarray, n: int, q: int, theta: float) -> np.ndarray:
    """Apply diag(1, e^{i theta}) on qubit q."""
    idx = np.arange(1 << n)
    mask = (idx >> q) & 1
    out = state.copy()
    out[mask == 1] *= np.exp(1j * theta)
    return out


def dynamic_qft_circuit_operator(n: int):
    """Operator generated by the literal dynamic circuit (all 2^n measurement
    branches enumerated).  Returns (matrix, branch_records).

    Protocol (derived from the bit-phase expansion, Eq. (4) of the report):
    process l = n, n-1, ..., 1 (qubit index q = l-1, which holds x_{l-1}):
        H on q, Z-measure -> b_l, collapse; if b_l = 1 apply
        R_{l-q'} = diag(1, e^{2 pi i / 2^{l-q'}}) to every still-unmeasured
        qubit q' = 0, ..., q-1.
    Output index k is assembled with b_l at bit position n-l.
    """
    N = 1 << n
    M = np.zeros((N, N), dtype=complex)

    def run(x: int, l: int, state: np.ndarray, k_acc: int, amp: float, rec: list):
        if l == 0:
            # all qubits have been measured: the state is a computational basis state
            assert np.count_nonzero(np.abs(state) > 1e-9) == 1
            idx = int(np.argmax(np.abs(state)))
            M[k_acc, x] += amp * state[idx]
            return
        q = l - 1
        st = _h_gate(state, n, q)
        # probability of outcome 1 on qubit q
        idx = np.arange(N)
        m1 = ((idx >> q) & 1) == 1
        p1 = float(np.sum(np.abs(st[m1]) ** 2))
        for b, prob in ((0, 1 - p1), (1, p1)):
            if prob < 1e-14:
                continue
            st2 = st.copy()
            if b == 0:
                st2[m1] = 0.0
            else:
                st2[~m1] = 0.0
            st2 /= np.sqrt(prob)
            if b == 1:
                for qq in range(q):
                    st2 = _phase_gate(st2, n, qq, 2 * np.pi / 2 ** (l - qq))
            run(x, l - 1, st2, k_acc | (b << (n - l)), amp * np.sqrt(prob), rec + [b])

    for x in range(N):
        state = np.zeros(N, dtype=complex)
        state[x] = 1.0
        run(x, n, state, 0, 1.0, [])
    return M


def dynamic_qft_sample_periodic(n: int, residue: int, period: int, shots: int, seed: int = 7):
    """Literal shot-by-shot simulation of the dynamic QFT+M circuit on the
    periodic state  sum_k |residue + period*k> / sqrt(m)."""
    rng = np.random.default_rng(seed)
    N = 1 << n
    psi0 = periodic_state(n, residue, period)
    idx = np.arange(N)
    counts = np.zeros(N, dtype=int)
    for _ in range(shots):
        st = psi0.copy()
        k = 0
        for l in range(n, 0, -1):
            q = l - 1
            st = _h_gate(st, n, q)
            m1 = ((idx >> q) & 1) == 1
            p1 = float(np.sum(np.abs(st[m1]) ** 2))
            b = 1 if rng.random() < p1 else 0
            st[m1 if b == 0 else ~m1] = 0.0
            st /= np.linalg.norm(st)
            if b == 1:
                for qq in range(q):
                    st = _phase_gate(st, n, qq, 2 * np.pi / 2 ** (l - qq))
            k |= b << (n - l)
        counts[k] += 1
    return counts


def fig_periodic():
    # literal-circuit check for n=1..3 (operator level)
    circuit_ok = {}
    for n in range(1, 4):
        Mc = dynamic_qft_circuit_operator(n)
        err = float(np.max(np.abs(Mc - qft_matrix(n))))
        circuit_ok[n] = err
        assert np.allclose(Mc, qft_matrix(n), atol=1e-10), (n, err)
    ASSETS["dynamic_circuit_operator_error"] = circuit_ok
    print("  literal dynamic-circuit operator == QFT for n=1..3: max err", max(circuit_ok.values()))

    n = 10
    psi = periodic_state(n)
    probs = np.abs(qft_matrix(n) @ psi) ** 2
    shots = 4000
    counts = dynamic_qft_sample_periodic(n, 3, 4, shots)
    top = np.argsort(-counts)[:4]
    emp = {int(i): int(counts[i]) for i in top}
    ASSETS["periodic10_dynamic_shots"] = {"n": n, "shots": shots, "peaks": [0, 256, 512, 768],
                                           "expected_prob": 0.25, "counts_at_peaks": emp,
                                           "emp_prob": {k: v / shots for k, v in emp.items()}}
    print("  periodic10 dynamic-circuit shots at peaks:", emp)

    fig, axes = plt.subplots(1, 3, figsize=(14.6, 3.5), gridspec_kw={"width_ratios": [1.35, 1, 1]})
    ax = axes[0]
    ks = np.arange(1 << n)
    ax.vlines(ks, 0, probs, color=C_DYN, lw=1.4)
    ax.scatter([0, 256, 512, 768], [0.25] * 4, color=C_DYN, s=18, zorder=4)
    for kk in [0, 256, 512, 768]:
        ax.text(kk, 0.262, f"{kk}\n0.25", ha="center", va="bottom", fontsize=8, color=C_DYN, fontweight="bold")
    ax.set_xlim(-25, 1049); ax.set_ylim(0, 0.41)
    ax.set_xticks([0, 128, 256, 384, 512, 640, 768, 896, 1023])
    ax.set_xticklabels(["0", "128", "256", "", "512", "", "768", "", "1023"], fontsize=8)
    ax.set_xlabel("output basis index k"); ax.set_ylabel("probability")
    ax.set_title("(a) Ideal QFT+M spectrum — four peaks, 1/4 each")
    ax.text(512, 0.378, "input:  Σ|3+4k⟩/√256,  n = 10", ha="center", fontsize=8.4, color="#475569")

    ax = axes[1]
    peaks = [0, 256, 512, 768]
    xpos = np.arange(4)
    vals = [counts[p] / shots for p in peaks]
    bars = ax.bar(xpos, vals, color=C_TEAL, width=0.58, zorder=3)
    ax.axhline(0.25, color=C_ROSE, ls="--", lw=1.5)
    for b, v in zip(bars, vals):
        kk = peaks[int(b.get_x() + b.get_width() / 2)]
        ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.3f}\n{counts[kk]}/{shots}",
                ha="center", va="bottom", fontsize=7.3)
    ax.set_xticks(xpos); ax.set_xticklabels([str(p) for p in peaks])
    ax.set_ylim(0, 0.40)
    ax.set_xlabel("peak index k"); ax.set_ylabel("empirical frequency")
    ax.set_title(f"(b) Dynamic-circuit simulation, {shots} shots")
    ax.text(-0.44, 0.385, "dashed: ideal 0.25\nshot noise only: |freq − 0.25| ≤ 0.02", ha="left", va="top",
            fontsize=7.4, color="#475569")

    ax = axes[2]
    ax.semilogy(ks[probs > 0], probs[probs > 0], ".", ms=2.2, color=C_DYN)
    ax.set_ylim(1e-32, 1)
    ax.set_xlabel("output basis index k"); ax.set_ylabel("probability (log)")
    ax.set_title("(c) Full spectrum on log scale — exact zeros at all other k")
    ax.text(512, 3e-27, "leakage to non-peak indices ≤ 10⁻²⁶\n(machine round-off; exact value 0)", ha="center", fontsize=7.8, color="#475569")

    fig.tight_layout()
    save(fig, "fig06_periodic")


# ----------------------------------------------------------------------------
# 6. Coppersmith AFFT_m error curves
# ----------------------------------------------------------------------------
def fig_afft():
    spec = importlib.util.spec_from_file_location("aqft", os.path.join(HERE, "05_aqft_dynamic_idea.py"))
    aqft = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(aqft)

    fig, axes = plt.subplots(1, 2, figsize=(12.6, 3.8))
    data = {}
    cols = {4: C_TEAL, 5: C_DYN, 6: C_ACC}
    for L in (4, 5, 6):
        Q = qft_matrix(L)
        ms = list(range(1, L + 1))
        errs = []
        for m in ms:
            A = aqft.afft_matrix(L, m)
            errs.append(float(np.max(np.abs(A - Q))))
        data[L] = {"m": ms, "max_abs_err": errs}
        ax = axes[0]
        ax.plot(ms, errs, "o-", color=cols[L], lw=2, ms=5, label=f"L = {L}:  max |AFFT$_m$ − QFT|")
        ax.plot(ms, [2 * np.pi * L * 2 ** (-m) for m in ms], "--", color=cols[L], lw=1.2, alpha=0.75)
        ax = axes[1]
        ax.semilogy(ms, [max(e, 1e-18) / (2 * np.pi * L * 2 ** (-m)) for e, m in zip(errs, ms)], "o-", color=cols[L], lw=2, ms=5,
                    label=f"L = {L}")
    ASSETS["afft_error"] = {str(k): v for k, v in data.items()}

    ax = axes[0]
    ax.set_yscale("log")
    ax.set_xlabel("truncation parameter m")
    ax.set_ylabel("max abs. difference (log)")
    ax.set_title("(a) AFFT$_m$ error vs m  (dashed: bound 2πL2$^{-m}$)")
    ax.set_xticks(range(1, 7))
    ax.legend(fontsize=7.8, loc="lower left")
    ax.text(4.55, 2e-1, "m = L → exact QFT", fontsize=8, color="#475569")

    ax = axes[1]
    ax.set_xlabel("truncation parameter m")
    ax.set_ylabel("actual error / bound  (log)")
    ax.set_title("(b) Bound 2πL2$^{-m}$ always holds, but is conservative")
    ax.set_xticks(range(1, 7))
    ax.set_ylim(1e-18, 3)
    ax.axhline(1.0, color=C_ROSE, ls=":", lw=1.4)
    ax.text(1.05, 1.35, "bound = 1 (never violated)", fontsize=7.6, color=C_ROSE)
    ax.text(3.3, 4e-17, "m = L: exact QFT (round-off only)", fontsize=7.4, color="#475569")
    ax.legend(fontsize=8, loc="center left")

    fig.tight_layout()
    save(fig, "fig07_afft")


# ----------------------------------------------------------------------------
# 7. AI evaluator score  S = N_qubit × N_gate
# ----------------------------------------------------------------------------
def fig_score():
    ns = np.arange(2, 41)
    ncr = ns * (ns - 1) // 2
    ntot = ns * (ns + 1) // 2 + ns // 2
    sstd = ns * ntot
    sdyn = ns ** 2
    ratio = sstd / sdyn
    marks = [4, 8, 10, 16, 37, 40]

    fig, axes = plt.subplots(1, 3, figsize=(14.4, 3.8), gridspec_kw={"width_ratios": [1.25, 1.05, 0.95]})
    ax = axes[0]
    ax.plot(ns, sstd, color=C_STD, lw=2.2, label="standard QFT  S$_{std}$ = n·N$_{tot}$ = Θ(n³)")
    ax.plot(ns, sdyn, color=C_DYN, lw=2.2, label="dynamic QFT  S$_{dyn}$ = n² = Θ(n²)")
    ax.plot(marks, [m * (m * (m + 1) // 2 + m // 2) for m in marks], "o", color=C_STD, ms=5)
    ax.plot(marks, [m * m for m in marks], "s", color=C_DYN, ms=5)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("n qubits (log)"); ax.set_ylabel("score = N$_{qubit}$ × N$_{gate}$ (log)")
    ax.set_title("(a) Anthropic-2026 evaluator objective")
    ax.legend(fontsize=7.8, loc="upper left")

    ax = axes[1]
    ax.plot(ns, ratio, color=C_ACC, lw=2.4)
    ax.plot(marks, [m * (m * (m + 1) // 2 + m // 2) / m ** 2 for m in marks], "o", color=C_ACC, ms=5)
    for m in [4, 16, 40]:
        r = m * (m * (m + 1) // 2 + m // 2) / m ** 2
        ax.annotate(f"n={m}: {r:.1f}×", xy=(m, r), xytext=(m * 0.55, r * 0.55), fontsize=8, color="#92400e",
                    arrowprops=dict(arrowstyle="->", color=C_ACC, lw=0.9))
    ax.set_xlabel("n qubits"); ax.set_ylabel("S$_{std}$ / S$_{dyn}$")
    ax.set_title("(b) Score improvement ratio = Θ(n)")

    ax = axes[2]
    sel = [4, 8, 16, 40]
    xs = np.arange(len(sel))
    cr = np.array([m * (m - 1) // 2 for m in sel]); sw = np.array([m // 2 for m in sel]); hh = np.array(sel)
    ax.bar(xs, hh, color="#c7d2fe", label="H (1q)")
    ax.bar(xs, cr, bottom=hh, color=C_DYN, label="controlled-R (2q)")
    ax.bar(xs, sw, bottom=hh + cr, color="#a5b4fc", label="SWAP")
    ax.plot(xs, sel, "s", color=C_TEAL, ms=7, label="dynamic: n midcircuit M")
    ax.set_yscale("log")
    ax.set_xticks(xs); ax.set_xticklabels([f"n={m}" for m in sel])
    ax.set_ylabel("gate count (log)")
    ax.set_title("(c) Gate budget: standard vs dynamic")
    ax.legend(fontsize=7.2, loc="upper left")

    rows = []
    for n in [4, 8, 10, 16, 37, 40]:
        rows.append(dict(n=n, n2q_std=n * (n - 1) // 2, ntot_std=n * (n + 1) // 2 + n // 2,
                         S_std=n * (n * (n + 1) // 2 + n // 2), S_dyn=n * n,
                         ratio=n * (n * (n + 1) // 2 + n // 2) / (n * n)))
    ASSETS["score"] = rows

    fig.tight_layout()
    save(fig, "fig08_score")


# ----------------------------------------------------------------------------
# 8. Idea A: dynamic QPE distribution + cost comparison
# ----------------------------------------------------------------------------
def fig_dynamic_qpe():
    t, phi = 3, 1 / 8
    psi = qpe_state_before_qft(phi, t)
    probs = np.abs(qft_matrix(t, inverse=True) @ psi) ** 2
    probs_dyn = np.abs(dynamic_qft_operator(t).conj().T @ psi) ** 2
    k = np.arange(1 << t)

    fig, axes = plt.subplots(1, 3, figsize=(14.4, 3.7), gridspec_kw={"width_ratios": [1.15, 1.1, 1.1]})

    ax = axes[0]
    ax.bar(k - 0.19, probs, width=0.38, color=C_STD, label="standard QPE (unitary QFT†)")
    ax.bar(k + 0.19, probs_dyn, width=0.38, color=C_DYN, label="dynamic QPE (dynamic QFT†)")
    ax.set_xticks(k); ax.set_xticklabels([f"|{b}⟩" for b in [format(i, "03b") for i in k]], fontsize=8)
    ax.set_xlabel("measured output basis state k (t = 3)")
    ax.set_ylabel("probability")
    ax.set_title("(a) Same output distribution — T gate, φ = 1/8")
    ax.legend(fontsize=7.8, loc="upper right")
    ax.text(4.45, 0.66, "argmax k = 1 (|001⟩)\nprob = 1.000\nmax|Δprob| ≈ 5×10⁻³²", ha="center", va="center", fontsize=8.2, color="#475569",
            bbox=dict(boxstyle="round,pad=0.35", fc="#f8fafc", ec="#cbd5e1"))

    ts = [3, 4, 5, 8, 16]
    ncr = [x * (x - 1) // 2 for x in ts]
    ax = axes[1]
    xs = np.arange(len(ts))
    ax.bar(xs - 0.19, ncr, width=0.38, color=C_STD, label="standard QFT†: controlled-R (2q)")
    ax.bar(xs + 0.19, ts, width=0.38, color=C_DYN, label="dynamic QFT†: midcircuit measurements")
    for x, a, b in zip(xs, ncr, ts):
        ax.text(x - 0.19, a + 2, str(a), ha="center", fontsize=7.6, color=C_SLATE)
        ax.text(x + 0.19, b + 2, str(b), ha="center", fontsize=7.6, color=C_DYN)
    ax.set_xticks(xs); ax.set_xticklabels([f"t={x}" for x in ts])
    ax.set_xlabel("phase-register size t")
    ax.set_ylabel("count")
    ax.set_title("(b) Cost: t(t−1)/2 two-qubit gates → t measurements")
    ax.legend(fontsize=7.6, loc="upper left")
    ax.set_ylim(0, max(ncr) * 1.22)

    ax = axes[2]
    tn = np.arange(2, 21)
    gate_ratio = (tn * (tn - 1) / 2) / tn       # (t-1)/2
    ax.plot(tn, gate_ratio, color=C_ACC, lw=2.4)
    ax.fill_between(tn, 0, gate_ratio, color=C_ACC, alpha=0.10)
    ax.set_xlabel("phase-register size t")
    ax.set_ylabel("(two-qubit gates) / (midcircuit measurements)")
    ax.set_title("(c) Two-qubit-gate reduction factor = (t−1)/2")
    for tv, (tx, ty) in [(3, (4.3, 3.3)), (8, (9.2, 6.0)), (16, (11.0, 8.9))]:
        r = (tv - 1) / 2
        ax.plot(tv, r, "o", color=C_ACC)
        ax.annotate(f"t={tv}: {r:.1f}×", xy=(tv, r), xytext=(tx, ty), fontsize=8, color="#92400e",
                    arrowprops=dict(arrowstyle="->", color=C_ACC, lw=0.9))

    ASSETS["dynamic_qpe"] = {"t": ts, "N_CR": ncr, "N_mid": ts,
                             "prob_t3": [float(x) for x in probs],
                             "max_abs_prob_diff": float(np.max(np.abs(probs - probs_dyn)))}
    fig.tight_layout()
    save(fig, "fig09_dynamic_qpe")


# ----------------------------------------------------------------------------
# 9. summary panel for the report (B-level checks overview)
# ----------------------------------------------------------------------------
def fig_summary():
    fig, axes = plt.subplots(1, 4, figsize=(14.6, 2.5))
    tiles = [
        ("B · QFT ≡ dynamic", "max|D − Q| ≤ 3.5×10⁻¹⁵", "for n = 1…5 (exact operator)", C_DYN),
        ("B · Periodic state n = 10", "0.25 × 4 peaks", "indices 0, 256, 512, 768", C_TEAL),
        ("B · Process fidelity", "F̂ = 0.975 vs exact 0.975", "unbiased estimator (m=20…500)", C_TEAL),
        ("C · New ideas", "same accuracy, cheaper", "C1 dynamic QPE · C2 AFFT · C3 score", C_ACC),
    ]
    for ax, (head, big, sub, col) in zip(axes, tiles):
        ax.axis("off")
        ax.add_patch(FancyBboxPatch((0.03, 0.06), 0.94, 0.88, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    transform=ax.transAxes, facecolor="#f8fafc", edgecolor=col, lw=1.6))
        ax.text(0.5, 0.77, head, ha="center", va="center", fontsize=9.4, fontweight="bold", color=col, transform=ax.transAxes)
        ax.text(0.5, 0.47, big, ha="center", va="center", fontsize=11.5, fontweight="bold", color=C_SLATE, transform=ax.transAxes)
        ax.text(0.5, 0.20, sub, ha="center", va="center", fontsize=8.0, color="#64748b", transform=ax.transAxes)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.98, bottom=0.02, wspace=0.08)
    save(fig, "fig10_summary")


def main():
    print("== generating report visual assets ==")
    fig_circuit()
    fig_derivation()
    fig_equivalence()
    fig_fidelity()
    fig_hardware()
    fig_periodic()
    fig_afft()
    fig_score()
    fig_dynamic_qpe()
    fig_summary()
    with open(os.path.join(RES_DIR, "visual_assets.json"), "w", encoding="utf-8") as f:
        json.dump(ASSETS, f, indent=2, ensure_ascii=False)
    print("wrote results/visual_assets.json")


if __name__ == "__main__":
    main()
