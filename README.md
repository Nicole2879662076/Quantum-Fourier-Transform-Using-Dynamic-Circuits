# Dynamic-Circuit Quantum Fourier Transform: Derivation, Process-Fidelity Certification, and Resource-Reduction Extensions

**A close reading of Bäumer, Tripathi, Seif, Lidar & Wang (2024), _Quantum Fourier Transform Using Dynamic Circuits_, Phys. Rev. Lett. 133, 150602 (2024) · arXiv:2403.09514 — with plain-language explanations, numerical reproductions and three extensions.**

AMA567 Quantum Computing for Data Science · Final Project Report (20% continuous assessment) · Prepared for Prof. Guofeng Zhang · December 20, 2026

**Repository:** <https://github.com/Nicole2879662076/Quantum-Fourier-Transform-Using-Dynamic-Circuits>
**Report PDF:** [`report.pdf`](report.pdf) · **Original paper:** [`Quantum Fourier Transform Using Dynamic Circuits.pdf`](Quantum%20Fourier%20Transform%20Using%20Dynamic%20Circuits.pdf) · **Code:** [`code/`](code/)

---

## Contents

- [Abstract](#abstract)
- [At a glance — what was verified locally](#at-a-glance--what-was-verified-locally)
- [Part I · Core of the paper (50%)](#part-i--core-of-the-paper-50)
  - [1. The problem: the last step before an answer is expensive](#1-the-problem-the-last-step-before-an-answer-is-expensive)
  - [2. The core idea: four steps from a coherent QFT to measure-and-adapt](#2-the-core-idea-four-steps-from-a-coherent-qft-to-measure-and-adapt)
  - [3. Certification: process fidelity and the FC-DD decoupling protocol](#3-certification-process-fidelity-and-the-fc-dd-decoupling-protocol)
  - [4. The hardware experiment and what the numbers mean](#4-the-hardware-experiment-and-what-the-numbers-mean)
- [Part II · Related literature review (30%)](#part-ii--related-literature-review-30)
- [Part III · New ideas and experiments (20%)](#part-iii--new-ideas-and-experiments-20)
- [Appendix · Data, key code & reproducibility](#appendix--data-key-code--reproducibility)
- [References](#references)

---

## Abstract

The quantum Fourier transform followed immediately by measurement (QFT+M) is the closing step of quantum phase estimation and Shor's algorithm, yet the usual textbook circuit spends n(n−1)/2 controlled-phase two-qubit gates on it and assumes that every pair of qubits can interact directly. Bäumer *et al.* [1] observed that this last step of a computation is a special place to save resources: once a measurement follows immediately, coherent conditional gates can be traded for midcircuit measurements plus classical feed-forward. Their dynamic circuit reaches the same QFT+M statistics with O(n) measurements, no two-qubit gates and no connectivity requirement, and their experiments on IBM's 127-qubit `ibm_kyiv` processor report certified process fidelities above 50% up to 16 qubits and above 1% up to 37 qubits, supported by a process-fidelity estimator and feed-forward-compensated dynamical decoupling (FC-DD). This report offers a close reading of the paper in plain language alongside its full technical content, reproduces the mathematical core by numerical simulation, and develops three extensions: Dynamic QPE, dynamic approximate QFT and an analysis of the circuit under an AI-oriented cost score. In local noiseless tests the dynamic operator agrees with the exact QFT to machine precision for n = 1…5; a literal simulation of the circuit agrees for n ≤ 3; a 4000-shot simulation reproduces the four-peak periodic-state spectrum; and the extensions keep the accuracy of their baselines while reducing two-qubit gates and cost scores.

**Structure & reporting weights:** `PART I — 50%` Core of the paper · `PART II — 30%` Related literature · `PART III — 20%` New ideas and experiments

---

## At a glance — what was verified locally

| Layer | Check | Result |
|---|---|---|
| B | Operator identity | max\|D − Q\| ≤ 3.5×10⁻¹⁵ for n = 1…5; literal circuit simulation for n = 1…3 |
| B | Periodic state, n = 10 | 4 peaks × 0.25 at indices 0, 256, 512, 768; 4000-shot dynamic-circuit simulation reproduces them |
| B | Process fidelity | F̂ = 0.975 vs exact 0.975 (Eq. 7 exact on a toy channel; Eq. 9 unbiased, sd ∝ 1/√m) |
| C | New ideas (vs B) | same accuracy, cheaper: C1 Dynamic QPE · C2 AFFT+dynamic · C3 Θ(n) score gain |

---

# Part I · Core of the paper (50%)

*Bäumer, Tripathi, Seif, Lidar & Wang (2024), Quantum Fourier Transform Using Dynamic Circuits, Phys. Rev. Lett. 133, 150602.*

## 1. The problem: the last step before an answer is expensive

Every quantum algorithm eventually has to hand an answer to a classical user. For a large family of algorithms the hand-over happens right after a **quantum Fourier transform** (QFT): quantum phase estimation (QPE) and Shor's factoring algorithm both end with an inverse QFT followed immediately by a measurement. On N = 2ⁿ computational-basis states the QFT is defined by

```
QFT_N |j⟩ = 1/√N · Σ_{k=0}^{N−1} e^{2πijk/N} |k⟩,   N = 2ⁿ.
```

In the standard unitary circuit (Lecture 5) one applies n Hadamards, n(n−1)/2 controlled-phase gates `CR_k = diag(1, 1, 1, e^{2πi/2^k})`, and ⌊n/2⌋ SWAPs. Therefore

```
N_CR(n) = n(n−1)/2,
N_tot(n) = n + n(n−1)/2 + ⌊n/2⌋ = n(n+1)/2 + ⌊n/2⌋ = O(n²).
```

Each controlled-phase gate couples two qubits that must be able to interact directly. On real hardware this coupling is expensive, and on a device with limited connectivity additional SWAP gates are needed to route the interactions. The central observation of the paper is easy to state: when the QFT is followed immediately by a measurement (QFT+M), nobody ever uses the full coherent output state, because only the probabilities of the measurement outcomes matter. A controlled operation whose control qubit is about to be measured can be carried out in the opposite order — measure the control first, then apply the conditional operation classically, conditioned on the outcome that was just read. Measurements and classical logic replace entangling gates. The idea goes back to Griffiths and Niu's semiclassical Fourier transform [5]; Bäumer *et al.* [1] turned it into a certified hardware demonstration and added the tools needed to prove that it works on real qubits.

> **In plain terms.** A useful picture is an optical one. A lens transforms a beam of light; if the beam carries a repeating pattern, the transformed beam concentrates into a few bright spots, and a detector placed there reveals the pattern's period. The QFT plays the role of the lens, the Hadamards and controlled-phase gates are the precisely shaped surfaces that bend the beam, and the final measurement is the detector. The paper's claim is that, because a detector sits right behind the lens, one may let the beam hit the detector piece by piece and use the recorded clicks to adjust the remaining light classically, rather than building a perfect all-in-one lens. Readers without a physics background can keep this picture in mind through the technical sections that follow.

This report has three objectives, matching the 50/30/20 structure of the course project. The first is to give a complete account of the paper — its problem, its derivation, its metric and its experiment (Part I, 50%). The second is to place the work in its research lineage, which runs from early QFT algorithms through semiclassical and approximate QFT, dynamic circuits, block-encoding methods and the recent use of AI agents in circuit design (Part II, 30%). The third is to test three extensions that grow naturally out of the paper: Dynamic QPE, a dynamic version of Coppersmith's approximate QFT, and an evaluation of dynamic circuits under the qubit-times-gate score used in a 2026 AI-for-quantum-circuits report (Part III, 20%). All numerical results are produced locally and are separated into three layers: **A** for numbers quoted from the hardware paper, **B** for our noiseless reproduction of the theory, and **C** for the new-idea simulations. Layer C is compared only with layer B, because both run on the same simulator and differ only in the ingredient being tested.

The report is written to be readable on two levels. The full equations, derivations and tables are kept for a technical reader; short *In plain terms* passages summarise the same idea in everyday language; and a few *Reflection* passages record what, in my reading, is genuinely illuminating or still uncertain about the work.

![Fig. 1 · Standard unitary QFT+M and dynamic QFT+M (n = 4 schematic)](figures/fig01_circuit.png)

*Fig. 1 · Standard unitary QFT+M and dynamic QFT+M (n = 4 schematic). (a) The unitary circuit applies H to every qubit, n(n−1)/2 controlled-phase gates R_k between every pair of qubits and a final measurement layer (12 gates in total for n = 4). (b) The dynamic circuit replaces every two-qubit gate by a midcircuit measurement and classical feed-forward of single-qubit phases: the measured bit b_ℓ is broadcast to all still-unmeasured qubits. For n = 4: 6 two-qubit gates → 0, 4 midcircuit measurements, no connectivity constraint.*

## 2. The core idea: four steps from a coherent QFT to measure-and-adapt

The replacement of controlled-phase gates by measurements is exact, and its proof is short enough to follow line by line. Each of the four steps removes a small obstacle; after the fourth, no two-qubit gate is left.

![Fig. 2 · The four-step derivation chain](figures/fig02_derivation.png)

*Fig. 2 · The four-step derivation chain: product form of the QFT → symmetry of the controlled-phase gate (control ↔ target) → deferred-measurement identity (measure the control, feed forward the unitary) → bit-by-bit expansion in which every phase term is a single-qubit rotation on an unmeasured qubit.*

### Step 1 · Writing the QFT as a product of single-qubit states

For N = 2ⁿ and an n-bit integer x_{n−1}⋯x_0 with x_{n−1} the most significant bit, the QFT acting on a computational basis state factors into a tensor product of n single-qubit states:

```
QFT_{2ⁿ} |x_{n−1}⋯x_0⟩ = ⊗_{ℓ=1}^{n} [ |0⟩ + e^{2πi·0.x_{ℓ−1}⋯x_0} |1⟩ ] / √2,
0.x_{ℓ−1}⋯x_0 := Σ_{m=0}^{ℓ−1} x_m 2^{−(ℓ−m)}.
```

Each factor is the usual Hadamard state (|0⟩ + e^{2πiθ}|1⟩)/√2, with a phase angle θ that depends on the bits of x. In the standard circuit this angle accumulates through the controlled rotations: a rotation controlled by qubit m adds 2πx_m/2^{ℓ−m} to the phase of factor ℓ. This is the form used in the course notes and the starting point for everything that follows.

### Step 2 · A controlled-phase gate is symmetric in control and target

```
⟨c,t|CR_k|c,t⟩ = e^{2πi·ct/2^k} = ⟨t,c|CR_k|t,c⟩   ⇒   CR_k^{c→t} = CR_k^{t→c},
CR_k = Σ_{b∈{0,1}} |b⟩⟨b|_c ⊗ R_k^b,   R_k = diag(1, e^{2πi/2^k}).
```

The matrix diag(1, 1, 1, e^{2πi/2^k}) singles out only the state |11⟩, so nothing in the definition says which qubit is the control and which is the target. The labels can be exchanged whenever that is convenient; this freedom is what allows the lower qubit to be treated as the control in the next step.

### Step 3 · Measuring the control first

```
CU = Σ_{b∈{0,1}} |b⟩⟨b|_c ⊗ U^b,   CU|c⟩|ψ⟩ = |c⟩ U^c|ψ⟩.
⟨b|_c CU |c⟩|ψ⟩ = δ_{bc} U^b|ψ⟩  →  "measure c first (outcome b) → classically feed-forward U^b on the target".
```

The right-hand side says what happens if the control qubit is measured before the gate: outcome b occurs with the same probability as in the coherent gate, and the target receives U^b. A measurement followed by a classically conditioned gate therefore reproduces the statistics of the controlled gate exactly. In the language of the course, this is the converse of the **principle of deferred measurement**: a measurement that would be performed at the end of a computation may instead be moved to the front of the controlled operation that depends on it, provided its outcome is stored classically and used to choose the later operation.

### Step 4 · Expanding the product and reading the phases bit by bit

```
QFT_{2ⁿ}|x⟩ = 1/√2ⁿ Σ_{b∈{0,1}ⁿ} exp(2πi Σ_{ℓ=1}^{n} b_ℓ·0.x_{ℓ−1}⋯x_0) |b⟩
            = 1/√2ⁿ Σ_b ∏_{ℓ=1}^{n} ∏_{m=0}^{ℓ−1} exp(2πi b_ℓ x_m / 2^{ℓ−m}) |b⟩.
```

Now look at one term in the double product. For a measured value b_ℓ, the factor exp(2πi b_ℓ x_m / 2^{ℓ−m}) is the phase that the single-qubit gate R_{ℓ−m} produces on qubit m when b_ℓ = 1; when b_ℓ = 0 the factor is 1 and no phase is needed. The exponent splits into independent single-qubit phases, and each phase on qubit m depends only on outcomes b_ℓ with ℓ > m. All the outcomes needed to correct qubit m are therefore obtained before qubit m itself is measured. Processing the qubits in the order ℓ = n, n−1, …, 1 makes that explicit, and the resulting procedure is Algorithm 1.

```text
ALGORITHM 1 · Dynamic QFT+M (qubits relabelled in the order of the bit-phase expansion)
Input:  qubit m (m = 0, ..., n-1) initially holds input bit x_m;
        R_k = diag(1, exp(2*pi*i / 2^k))
For l = n, n-1, ..., 1:
    apply H to qubit l-1
    measure qubit l-1 in the Z basis -> b_l
    store b_l as bit (n - l) of the output
    if b_l == 1:
        for m = 0, ..., l-2:
            apply R_{l-m} to qubit m        # classical feed-forward; qubit m is unmeasured
Return: outcome bit string (b_1, ..., b_n)
```

> **In plain terms.** Imagine a row of n switches, each holding one bit of the input, and a row of n lamps that will display the output one at a time. The algorithm reads the lamps from the last one to the first. For each lamp, it gently mixes its switch with a fifty-fifty Hadamard step and then looks at it, recording 0 or 1. The recorded bit tells how much small rotation the remaining, unread switches need in order to match the ideal Fourier pattern. Because a switch is read only after all the information it still needs has been extracted, the result is identical to the all-at-once coherent Fourier transform. The only extra equipment is a classical wire that carries the recorded bit to the remaining switches, and that wire can fan out to many switches at once.

**Resource bill:** N₂q: n(n−1)/2 → 0, N_mid: 0 → n = O(n), connectivity needed: none.

The trade is exact rather than approximate whenever the measurement immediately follows the QFT, which is the case in QPE and in Shor's algorithm. When an outcome b_ℓ = 1 occurs, the algorithm applies phases to qubits 0, …, ℓ−2, so on average the number of feed-forward rotations is also of order n(n−1)/4. These are single-qubit virtual-Z rotations or classically conditioned phase updates, far cheaper than two-qubit gates and free of connectivity constraints. The dynamic algorithm does not make every cost disappear; it moves the cost from coherent entangling operations to measurement, classical control and single-qubit phase updates.

We verified the derivation numerically at three levels (layer B, see the Appendix). The operator built from the bit-phase expansion equals the standard QFT matrix up to double-precision round-off for n = 1…5 (max|D − Q| ≤ 3.5×10⁻¹⁵), and a literal simulation of Algorithm 1 — H gates, midcircuit measurements with collapse, feed-forward phases and all 2ⁿ measurement branches — reproduces the full QFT matrix for n = 1, 2, 3 with error ≤ 1.5×10⁻¹⁵. A 4000-shot simulation of the same circuit on the n = 10 periodic state reproduces the four peaks of Fig. 6.

![Fig. 3 · Resource scaling and the brute-force operator check (layer B)](figures/fig03_equivalence.png)

*Fig. 3 · Resource scaling and the brute-force operator check (layer B). (a) Gate counts versus n on a log scale: the unitary QFT needs n(n+1)/2 + ⌊n/2⌋ gates (of which n(n−1)/2 are two-qubit controlled-R), while the dynamic QFT needs only n midcircuit measurements. At n = 16, 120 two-qubit gates become 0; at n = 40, 780 become 0. (b) max|D − Q| between the operator generated from the bit-phase expansion and the exact QFT matrix for n = 1…5 — machine precision only.*

> **Reflection.** The proof is unusually friendly for a quantum-algorithm result: every step is an identity rather than an approximation, and the only subtle decision is the order in which the qubits are processed. When I first implemented the circuit literally, the bit order caught me out, because the measured outcomes are assembled into the output integer in reverse order relative to the physical qubits. That reversal is not a bug in the derivation; it is the usual qubit-ordering convention of the QFT circuit, the same one that a unitary circuit would fix with SWAP gates. The dynamic version absorbs it into classical post-processing, which costs nothing. Seeing this in simulation made the abstract identity feel concrete.

## 3. Certification: process fidelity and the FC-DD decoupling protocol

A hardware demonstration needs a number that says how close the device came to the ideal circuit, and the number has to be defined carefully. The authors of Ref. [1] define the **process fidelity** of a channel V = ΠU — the unitary U followed by a Z-basis projective measurement Π — against its noisy realisation Ṽ = ΠŨ:

```
F_proc(V, Ṽ) = F(ρ_V, ρ_Ṽ) = ‖√ρ_V √ρ_Ṽ‖₁²
             = ( (1/2ⁿ) · Σ_{k=1}^{2ⁿ} √Pr( k | G_QFT(|ψ_k⟩⟨ψ_k|) ) )²,
```

where |ψ_k⟩ := QFT†|k⟩ and Pr(x|ρ) is the probability of outcome x. This is a proper Uhlmann/Choi fidelity between two channels, in contrast with the normalised classical fidelities used in earlier benchmarking proposals, which do not define a quantum fidelity. A value of 1 means that the noisy implementation is statistically indistinguishable from the ideal one; smaller values measure how much of the output distribution is corrupted. The input states are easy to prepare:

```
QFT†|k⟩ = ⊗_{ℓ=1}^{n} R_z(−2πk/2^ℓ) H^{⊗n}|0⟩   (single-qubit Z rotations can be virtual/noiseless).
```

> **In plain terms.** Think of a driving test for a quantum processor. For each of many known questions, the test measures what the processor answers and compares it with the answer key. The process fidelity is the average squared overlap between the noisy answer distribution and the ideal one, so a perfect device scores 1. The clever part is how the questions are prepared. The ideal input that should lead to answer k is QFT†|k⟩, and these inputs can be prepared with n Hadamards and single-qubit phase rotations only. Because the rotations are virtual — implemented by a software update of the phase of later pulses — they add essentially no noise. The test therefore probes the QFT itself rather than the state-preparation step.

Preparing all 2ⁿ inputs would be prohibitively expensive, so the authors sample m random bit strings k_ℓ uniformly from {0, …, 2ⁿ−1} and use the unbiased estimator

```
F_proc ≈ [m/(m−1)] ( (1/m) Σ_{ℓ=1}^{m} √P_ℓ )² − [1/(m(m−1))] Σ_{ℓ=1}^{m} P_ℓ,
P_ℓ := Pr(k_ℓ | G_QFT(|ψ_{k_ℓ}⟩⟨ψ_{k_ℓ}|)).
```

The experiment uses m = 20 random strings and 2000 shots each. The correction term removes the bias that would come from averaging square roots of noisy estimates.

```text
ALGORITHM 2 · Monte-Carlo estimation of the process fidelity
Input:  noisy QFT circuit G_QFT, number of samples m, shots s per sample
Draw k_1, ..., k_m uniformly from {0, ..., 2^n - 1}
For l = 1, ..., m:
    prepare |psi_{k_l}> = QFT^dagger |k_l>   # virtual R_z rotations + H^{otimes n}
    run s shots of G_QFT; P_l = fraction of outcomes equal to k_l
Return:  m/(m-1) * ( (1/m) * sum_l sqrt(P_l) )^2
         - (1/(m*(m-1))) * sum_l P_l
```

A second methodological contribution concerns how to keep the qubits quiet during the circuit. Superconducting qubits slowly lose their state to their environment, characterised by the relaxation time T₁ and the coherence time T₂. Dynamical decoupling fights this drift by inserting short sequences of pulses that average the environmental interaction to zero, much as an echo cancels a delayed reflection in acoustics. The feed-forward step complicates matters: while the control electronics process a measurement outcome and prepare the next conditional pulse, roughly τ_FF = 653 ns pass during which no DD pulse can be sent. The paper's **feed-forward-compensated dynamical decoupling** (FC-DD) works around this gap. The readout pulse lasts τ_readout = 1244 ns, consisting of a 781 ns measurement pulse and a 463 ns delay. Two uniformly spaced X pulses (the X2 sequence) bracket the τ_FF window, and the remaining τ = τ_readout − τ_FF = 591 ns receives a symmetrised XY4 sequence with intervals τ/8, τ/4, τ/4, τ/4, τ/8.

![Fig. 4 · Validation of the process-fidelity formula and estimator (layer B, toy depolarising channel)](figures/fig04_fidelity.png)

*Fig. 4 · Validation of the process-fidelity formula and estimator (layer B, toy depolarising channel ρ → (1−p)ρ + pI/d). (a) Exact Eq. (7) gives F_proc = 1 − p + p/d for n = 2, 3, 4; the analytic lines and the numerical points coincide. (b) Monte-Carlo distribution of the estimator of Eq. (9) (n = 1, p = 0.05, 2000 shots, 3000 repetitions, m = 20/100/500): the mean equals the exact value 0.9750 in all cases and the standard deviations are 0.78, 0.36, 0.16 ×10⁻³. (c) The standard deviation falls as 1/√m; the bias of both the unbiased and the naive form is below 6.5×10⁻⁶ at 2000 shots, so the correction term matters mainly in the low-shot regime.*

> **Reflection.** A process fidelity of 0.88 sounds like a B-plus, but its meaning depends entirely on the definition. The authors could have used a normalised classical fidelity, which is easier to compute and would have produced larger-looking numbers. They chose a Uhlmann fidelity instead, which treats the noisy channel as a quantum object before it is measured. This choice makes the benchmark stricter and the comparison with other platforms more honest. Similar care appears in the FC-DD design: instead of optimising a pulse sequence for a circuit that never pauses, the sequence is shaped around the one interval where pulses are forbidden. The methodological lesson is that on real hardware, a protocol has to be designed together with the timing of the device rather than added afterwards.

## 4. The hardware experiment and what the numbers mean

The experiments run on IBM's 127-qubit superconducting processor `ibm_kyiv`. Forty qubits were chosen for the dynamic circuits; their median relaxation and coherence times are T₁ = 306 μs and T₂ = 206 μs, the median single-qubit gate error is 2.0×10⁻⁴, the readout error is 4.5×10⁻³ and the median two-qubit gate error is 1.1×10⁻². On the same device the authors compare unitary and dynamic implementations of QFT+M.

| Result (paper-reported, layer A) | value | notes |
|---|---|---|
| F_proc > 50% up to | **16 qubits** | dynamic circuit, with FC-DD |
| F_proc > 1% up to | **37 qubits** | dynamic circuit; unitary + DD reaches only 11 |
| F_proc at n = 10 | **0.88** (dynamic) vs **0.06** (unitary) | with DD |
| Average result success probability = 100% up to | 38 qubits | supplement, plurality-vote metric |
| without DD | F_proc below 1% for n > 9 | motivates FC-DD |

![Fig. 5 · Headline hardware results (layer A, quoted only) and the ideal reference (layer B)](figures/fig05_hardware.png)

*Fig. 5 · Headline hardware results (layer A, quoted only) and the ideal reference (layer B). (a) At n = 10 the paper reports F_proc = 0.88 for the dynamic circuit and 0.06 for the unitary circuit (both with DD), against the noiseless ceiling 1.00; the vertical distance is the hardware gap (≈ 0.12 and ≈ 0.94), not a reproduction error. (b) Largest n meeting each criterion: F_proc > 50% up to 16 qubits and > 1% up to 37 qubits for the dynamic circuit, versus 11 qubits for the unitary circuit with DD; the supplementary result-success metric reaches 38 qubits. These numbers are quoted from Ref. [1] and are not reproduced locally (no IBM hardware).*

The authors also make the advantage visible on a concrete state. They prepare the 10-qubit periodic state

```
|ψ_per⟩ = (1/√256) Σ_{k=0}^{255} |3+4k⟩.
```

This state is an equal superposition of every fourth computational basis state starting at 3. After an ideal QFT it becomes four sharp peaks at k = 0, 256, 512, 768, each with probability 1/4. A device with good fidelity shows those four peaks; a noisy device smears them into a flatter distribution. The paper reports that the dynamic implementation produces sharp peaks close to the ideal pattern, while the unitary implementation with DD produces a visibly flatter distribution, consistent with their reported fidelities of 88% and 6% at n = 10. Our noiseless reproduction of the ideal spectrum and a 4000-shot simulation of the literal dynamic circuit are shown in Fig. 6.

![Fig. 6 · n = 10 periodic state (layer B; the ideal side of paper Fig. 2(c))](figures/fig06_periodic.png)

*Fig. 6 · n = 10 periodic state (layer B; the ideal side of paper Fig. 2(c)). (a) Ideal QFT+M spectrum: exactly four peaks at k = 0, 256, 512, 768 with probability 0.25 each. (b) 4000 shots of the literal dynamic circuit (H, midcircuit measurement, classical feed-forward): empirical frequencies 0.243, 0.252, 0.259 and 0.246, consistent with 0.25 within shot noise (|Δ| ≤ 0.02). (c) The same ideal spectrum on a logarithmic scale: every other outcome has probability ≤ 10⁻²⁶ (machine round-off; exactly zero analytically).*

> **In plain terms.** Four peaks out of 1024 possible outcomes is an easy pattern to recognise by eye. The periodic state was chosen precisely because its Fourier transform has a small number of large, well-separated peaks: if the hardware is working, those peaks stand out against a low background; if noise scrambles the phases, probability leaks into the other 1020 outcomes and the peaks become shallow. The experiment is therefore a transparent visual test that complements the single-number process fidelity.

> **Reflection.** At n = 10 the paper's dynamic circuit reaches F_proc = 0.88 while the unitary circuit reaches 0.06. The contrast is striking, but it is worth reading carefully. The 0.88 is a hardware number obtained with a carefully calibrated device and a decoupling sequence; the 1.00 in Fig. 5 is a noiseless simulation and cannot be beaten by any experiment. The difference between 0.88 and 1.00 is the price of running on real qubits, and most of it comes from readout and decoherence during the feed-forward delays. What makes the comparison convincing is that both implementations were run on the same device with the same metric: the dynamic circuit does not reduce noise in an abstract sense, it prevents the noise from accumulating over a long chain of two-qubit gates.

**Conclusions of the paper (core):** (i) QFT+M can be implemented with O(n) midcircuit measurements instead of O(n²) two-qubit gates, with no connectivity constraints; (ii) the first hardware demonstration of this subroutine (IBM `ibm_kyiv`) with a certified process fidelity substantially exceeding previous platform reports; (iii) two methodological contributions — the process-fidelity estimator and FC-DD.

**Limitations.** The construction applies only when the measurement immediately follows the QFT, although QPE and Shor's algorithm satisfy this. It needs low-noise midcircuit measurement and classical feed-forward, which are not universal on existing hardware. Without DD the fidelity falls below 1% for n > 9, and the experiment reaches about 40 qubits. The fidelity thresholds are not directly comparable with ordinary gate-count benchmarks.

---

# Part II · Related literature review (30%)

The chosen paper sits where two long lines of research meet: a theoretical line about performing Fourier transforms with measurements, and an experimental line about running adaptive, measurement-based circuits on superconducting hardware. This section follows the two lines separately and then brings them together.

**Fig. 7 · Literature map (text form, four streams)**

| Stream | Timeline of key works |
|---|---|
| QFT / QPE algorithms | 1994 Coppersmith, approximate QFT (AFFT_m) · 1995 Kitaev, quantum phase estimation · 1996 Griffiths & Niu, semiclassical QFT (measurement + feed-forward); Barenco *et al.*, AFFT + decoherence · 1997 Shor, factoring → order finding |
| Dynamic circuits (hardware) | 2021 Córcoles *et al.*, dynamic circuit in an algorithm · 2023 Foss-Feig *et al.*, advantage of adaptive circuits · 2024 Bäumer *et al.* (PRX Quantum), long-range entanglement · **2024 Bäumer *et al.* (PRL), THIS PAPER: dynamic QFT+M, O(n²) → O(n), 0 two-qubit gates, F_proc, FC-DD, 37 qubits > 1%** |
| Block encoding / QSVT / synthesis | 2019 Gilyén *et al.*, quantum singular value transformation · 2025–26 Zhang group, dictionary / binary-tree block encoding, CNOT-count & depth reductions |
| AI-guided circuit design | 2026 Anthropic, evaluator-guided Claude circuit search (objective S = N_qubit × N_gate; 7/8 primitives improved) · 2026 Google DeepMind, Gemini agents + Lean 4 formal verification (quantum arithmetic 290×, search 2.57×, fusion 12×) |

## 1. The algorithmic line: QFT at the end of phase estimation and factoring

Quantum phase estimation [4] turns a hidden phase into a measurable number. If a state |u⟩ satisfies U|u⟩ = e^{2πiφ}|u⟩, QPE prepares a t-qubit register in the state `(1/√2ᵗ) Σ_{k=0}^{2ᵗ−1} e^{2πiφk}|k⟩`, applies the inverse QFT and measures the register; the most likely outcome is the binary approximation of φ with t bits. The inverse QFT itself costs t(t−1)/2 controlled-phase gates plus t Hadamards, all before the measurement. Shor's factoring algorithm [3] reduces integer factoring to order finding and then calls QPE on the operator U|y⟩ = |ay mod N⟩; the same QFT-then-measure block appears at its end. Standard conventions for qubits, gates and the QFT follow Nielsen and Chuang [2].

> **In plain terms.** Phase estimation is a clever way of reading a dial that is hidden inside a quantum state. The first part of the circuit writes the dial's position into the relative phases of a register of qubits; the inverse QFT then acts like a decoder that turns those phases into a single number, and the measurement displays that number. Factoring an integer is reduced to finding the period of a modular sequence, and finding a period is exactly a phase-estimation problem. The decoder at the end is therefore one of the most frequently used pieces of code in quantum computing.

## 2. Semiclassical and approximate QFT

Griffiths and Niu [5] made the first move away from a fully coherent QFT in 1996. They noticed that in a Fourier transform that ends in measurement, each controlled rotation can be replaced by a measurement of its control qubit and a classically conditioned rotation on the target: the **semiclassical** Fourier transform. In the same decade Coppersmith [6] attacked the cost from the other side. His approximate Fourier transform AFFT_m keeps only the phase terms with L−m ≤ j+k ≤ L−1, discarding the very small rotations that contribute little to the final state; the resulting operator differs from the exact QFT by at most 2πL2⁻ᵐ and uses O(Lm) gates instead of O(L²). Barenco *et al.* [7] studied how this approximation interacts with decoherence. The two ideas are complementary: Griffiths–Niu removes the need for coherent conditional gates in principle, and Coppersmith reduces the amount of phase information that has to be kept.

## 3. Dynamic circuits on hardware

A **dynamic** quantum circuit is one in which measurements happen in the middle of the circuit and their classical outcomes steer later gates within the same run. Córcoles *et al.* [8] used a dynamic circuit inside a quantum algorithm on superconducting qubits; Foss-Feig *et al.* [9] reported an experimental advantage for adaptive circuits; Bäumer *et al.* [10] used midcircuit measurements to create long-range entanglement. These experiments established that midcircuit measurement and feed-forward can work on real hardware, but they did not apply the capability to a core algorithmic building block such as QFT+M, and they did not certify the resulting channel with a proper quantum fidelity. Earlier measurement-based proposals also tended to require post-selection, special input states or extra classical rotations. Ref. [1] differs in applying a **semiclassical fan-out** operation — one classical bit broadcasting to many qubits in parallel — to an arbitrary input state, with no post-selection and a fidelity metric defined for the full unitary-plus-measurement channel.

## 4. Adjacent resource-reduction work and AI-assisted circuit design

A wider programme in quantum algorithm design aims at reducing the **coherent** resources a computation needs. Quantum singular value transformation (QSVT) [11] applies polynomial transformations to a block-encoded operator A = ⟨0|U|0⟩ with O(d) queries and O(1) ancillas, a framework in which QPE is a special case. Circuit-level block-encoding constructions from Guofeng Zhang's group — dictionary-based block encoding [12], binary-tree block encoding [13], CNOT-count reduction [14] and quantum tensor SVD [15] — aim at fewer CNOTs and shallower depth. All of these approaches work inside the coherent-circuit model. The dynamic QFT takes a different exit: it keeps the same transformation but moves conditional logic out of the quantum machine into classical control.

The year 2026 added a new voice to this discussion. Anthropic [16] described an evaluator-guided loop in which Claude searched for improved quantum-circuit primitives, scoring candidates with the product of qubit count and gate count, S = N_qubit·N_gate, and reporting improvements on seven of eight primitives. Google DeepMind [17] described teams of Gemini agents that searched quantum programs while Lean 4 checked correctness and cost, with reported gains such as 290× for quantum arithmetic and 2.57× for parallel search. An OpenAI report [18] includes a quantum parallel repetition theorem. These are preprints or technical reports rather than peer-reviewed papers, and they are used here only for the concrete cost objective S, not as evidence about the dynamic QFT itself.

## 5. Where the gap is: comparative positioning

| stream | representative | main idea | leaves open |
|---|---|---|---|
| QPE / Shor | Kitaev 1995; Shor 1997 | QFT+M at tail of algorithm | O(n²) gates in QFT |
| semiclassical QFT | Griffiths & Niu 1996 | measurement + feed-forward replaces coherent conditional | no hardware demo, no fidelity certification |
| approximate QFT | Coppersmith 1994 | drop small rotations: error ≤ 2πL2⁻ᵐ, gates O(Lm) | approximation error; not exact |
| dynamic circuits | Córcoles 2021; Foss-Feig 2023; Bäumer 2024 PRX Q | midcircuit measurement + feed-forward | not applied to QFT+M; no process fidelity |
| block encoding / QSVT | Gilyén 2019; Zhang group 2025–26 | O(d) queries / CNOT-depth optimization | still coherent circuit cost |
| AI circuit design | Anthropic 2026; DeepMind 2026 | LLM search with evaluator / Lean | not yet applied to dynamic circuits |
| **this paper** | **Bäumer et al. 2024** | **dynamic QFT+M: O(n²) → O(n), 0 two-qubit gates, no connectivity; first demo + F_proc + FC-DD** | **only QFT-then-measure case; hardware limited** |

**Synthesis.** The work is not an isolated trick: it combines Griffiths–Niu's measurement-based QFT with the dynamic-circuit experimental capability and proves the resource claim on hardware. It is the missing "core algorithmic primitive" demonstration between semiclassical QFT theory and the 2026 automated circuit-design programme; this motivates the proposals in Part III.

> **Reflection.** The table makes the contribution of Ref. [1] look narrower and stronger at the same time. The algorithm is not new — Griffiths and Niu wrote down the measurement-based version in 1996 — so the value of the paper lies in showing that the construction survives real device noise, and in providing the two tools that make the claim checkable: a proper channel fidelity and a decoupling sequence designed around the dead time of feed-forward. Reading it as a *certification* paper rather than an *algorithm* paper explains why so much of its space is devoted to a fidelity estimator and to pulse timing.

---

# Part III · New ideas and experiments (20%)

The paper closes with the suggestion that the same measurement-first logic may help other subroutines. The three studies below take that suggestion seriously. They are pilot experiments: small, noiseless simulations on the same machine and with the same conventions as the layer-B baseline. Comparisons are always made between C and B, so that any difference comes from the proposed change and not from a change of simulator. Layer-A hardware numbers appear only as a reference ceiling.

## 1. Idea A — Dynamic QPE: replace the inverse QFT by dynamic QFT†

QPE already ends with an inverse QFT followed by a measurement. Replacing that inverse QFT by its dynamic counterpart is therefore the most direct application of the paper. The register is prepared in the QPE state and then decoded by

```
QFT† → dynamic QFT†:    N_CR = t(t−1)/2 → 0,    N_mid = 0 → t.
```

For the Lecture-5 T-gate example (φ = 1/8, t = 3) the standard and the dynamic QPE both give argmax k = 1 (|001⟩) with success probability 1.0, and the largest difference between their outcome probabilities is about 5×10⁻³², which is round-off. At t = 16 the inverse QFT would need 120 controlled-R gates in the standard circuit; the dynamic version needs none and uses 16 midcircuit measurements instead. The cost reduction grows as (t−1)/2.

![Fig. 8 · Idea A: Dynamic QPE (layer C vs layer B, noiseless)](figures/fig09_dynamic_qpe.png)

*Fig. 8 · Idea A: Dynamic QPE (layer C vs layer B, noiseless). (a) For the T-gate example (t = 3, φ = 1/8), standard and dynamic QPE produce the same output distribution: argmax k = 1 (|001⟩) with probability 1.000; max|Δprob| ≈ 5×10⁻³². (b) Cost accounting: t(t−1)/2 controlled-R gates are replaced by t midcircuit measurements (t = 16: 120 two-qubit gates → 16 measurements, 0 two-qubit gates). (c) The two-qubit-gate reduction factor grows as (t−1)/2 (t = 16: 7.5×).*

The experiment I would run next sweeps t ∈ {3, 4, 5, 8, 16} and φ ∈ {1/8, 1/4, 0.2}, compares success probability, total-variation distance and F_proc between the two versions, and adds a toy noise model with depolarising and readout errors to locate the point where the dynamic version begins to win. The noiseless claim is deliberately narrow: with exact phases the output distributions are identical, while the two-qubit gate count is strictly lower.

## 2. Idea B — Dynamic approximate QFT: a tunable error–cost trade-off

Coppersmith's approximate QFT reduces the number of phase terms by discarding the smallest rotations. The phase sum keeps only pairs with L−m ≤ j+k ≤ L−1:

```
Y_c = (1/√2^L) Σ_a X_a exp( (2πi/2^L) Σ_{j,k: L−m ≤ j+k ≤ L−1} a_j c_k 2^{j+k} ),
error ≤ 2πL2^{−m},   gates ~ O(Lm).
```

We implemented this expression exactly for L = 4, 5, 6 and measured max|AFFT_m − QFT|. For L = 5 the error is 0.35185 at m = 1, 0.16666 at m = 3, 0.03465 at m = 4 and zero at m = 5 = L. For L = 6 it falls from 0.2497 at m = 1 to 0.0607 at m = 4, 0.0123 at m = 5 and zero at m = 6. The bound 2πL2⁻ᵐ is never violated, although it is conservative by one to two orders of magnitude. Combining the truncated transform with the dynamic circuit removes the remaining two-qubit gates, leaving O(L) midcircuit measurements and m-dependent classical phase work. The exact dynamic QFT corresponds to m = L and serves as the layer-B baseline.

![Fig. 9 · Idea B: Coppersmith AFFT_m truncation error (layer C vs exact QFT)](figures/fig07_afft.png)

*Fig. 9 · Idea B: Coppersmith AFFT_m truncation error (layer C vs exact QFT). (a) max|AFFT_m − QFT| versus truncation parameter m for L = 4, 5, 6 (solid, log scale); dashed curves are the bound 2πL2⁻ᵐ. The error drops sharply once m approaches L and is zero (machine precision) at m = L. (b) Ratio of actual error to the bound: the bound always holds (ratio < 1) but is conservative by one to two orders of magnitude. The cost of the approximate transform is O(Lm) phase terms instead of O(L²); combined with the dynamic circuit the residual two-qubit gates vanish and only O(L) midcircuit measurements remain.*

> **In plain terms.** An approximate Fourier transform is like rounding the tiny rotations of a dial. A rotation of a few millionths of a turn barely changes the final probability distribution, so dropping it saves a gate while costing only a small, quantified error. The parameter m controls how many of the smallest rotations are kept: small m means a short circuit with a larger error, large m means a longer circuit with a smaller error. The margin between the measured error and the theoretical bound shows that the bound is safe to use when choosing m for a target accuracy.

The next step would be a full (m, error, cost) Pareto curve for L = 4, 5, 6: for each m scan the maximum phase angle and state fidelity on a test superposition and compare with the exact dynamic QFT (m = L) as the layer-B baseline. Choosing m ≈ log₂L + log₂(1/ε) is expected to meet a target error ε with a shorter circuit.

## 3. Idea C — Dynamic circuits under an AI circuit-design score

A 2026 Anthropic report [16] scored improved circuit primitives by the product of qubit count and gate count, S = N_qubit × N_gate. For the standard QFT, N_tot = n(n+1)/2 + ⌊n/2⌋ ~ n²/2, so S_std = nN_tot = Θ(n³). For the dynamic QFT, N_mid = n and therefore S_dyn = n² = Θ(n²). The ratio

```
S_std / S_dyn = N_tot / n = Θ(n)
```

equals 3.0 at n = 4, 9.0 at n = 16 and 21.0 at n = 40. An evaluator that scores circuits by S would therefore rank the dynamic QFT above the standard one by a margin that grows linearly with the number of qubits. A natural follow-up experiment is to give a template family of dynamic QFT circuits with k = 1, …, n midcircuit measurements to an evaluator-guided search loop of the Anthropic type, or to a Lean 4 proof assistant in the DeepMind setting, and let the search choose the measurement pattern under the S reward. This is a proposal for a computational experiment, not a result reported here.

![Fig. 10 · Idea C: Anthropic-2026 evaluator score S = N_qubit × N_gate (layer B vs C)](figures/fig08_score.png)

*Fig. 10 · Idea C: Anthropic-2026 evaluator score S = N_qubit × N_gate (layer B vs C). (a) Standard QFT gives S_std = n·N_tot = Θ(n³) while dynamic QFT gives S_dyn = n² = Θ(n²) (log–log; markers at n = 4, 8, 10, 16, 37, 40). (b) Improvement ratio S_std/S_dyn = Θ(n): 3.0× at n = 4, 9.0× at n = 16, 21.0× at n = 40. (c) Gate budget of the standard circuit (H, controlled-R, SWAP) against the n midcircuit measurements of the dynamic circuit.*

> **Reflection.** The score S is a proxy, and it is worth being explicit about what it does not say. Fewer gates and fewer qubits usually mean less noise, but S ignores gate type, depth, connectivity and measurement error, all of which matter on hardware. The Θ(n) improvement is a statement about the proxy, not a runtime claim for Shor's algorithm. Its value is as a search signal: an automated circuit designer that rewards small S will find the dynamic construction attractive, and once it is in the candidate pool, a physical cost model can decide whether it wins on a particular device. Keeping the proxy and the physical claim apart is, to my mind, the main lesson of reading the 2026 AI papers alongside this one.

## 4. Common experimental protocol and risks

| element | design |
|---|---|
| independent variable | t / n (3…40), φ / m, whether dynamic, noise level p |
| dependent variables | success probability, process fidelity F_proc (Eq. 7), TV distance, N_2q, N_mid, depth, S = N_q N_g |
| baselines (B) | standard unitary QFT/QPE, exact QFT (for AFFT), standard QFT score |
| controls | same input/shots/seed; no-DD vs toy DD; m = 20/2000 shots as in paper |
| statistics | mean ± SD over shots; bootstrap over input bitstrings; exact values reported |
| risks | noise-model mismatch; symbolic correctness vs verifier statement; device-dependent thresholds |

**What the pilot data shows (C vs B):** C1 preserves the success probability 1.0 while reducing N_2q from 3 to 0 for t = 3; C2 reduces the error from 0.352 to 0 as m grows for L = 5, with the bound valid and conservative; C3 gives a Θ(n) improvement of the score ratio from 3.0× to 21.0×. **What it does not show:** a hardware advantage on IBM processors or robustness under realistic noise. Establishing that requires noisy simulators and, in the end, hardware.

## 5. Discussion, limitations and outlook

Stepping back, the paper and our reproduction together tell a coherent story about where the cost of a quantum computation sits. The standard QFT spends its resources on coherent two-qubit gates that must act before the measurement; the dynamic QFT replaces them with measurements, classical wires and single-qubit phases. Neither version is universally better. The dynamic one needs midcircuit measurement and fast classical feed-forward, both of which are hard on many platforms; the standard one needs connectivity and low two-qubit gate error, which are hard on large devices. The value of the construction is that it offers a second point on the trade-off curve, and the value of the paper is that it measures that point carefully on real hardware.

Three methodological points stay with me after this study. The first is the power of the converse of deferred measurement: a measurement does not have to be the end of quantum information flow, because its classical outcome can still steer quantum gates. The second is the discipline of defining a proper metric before making a claim. The process fidelity of Eq. (7) is harder to compute than a classical fidelity, but it is the quantity a quantum-information researcher would accept. The third is the honest separation of layers: the paper's 0.88 at n = 10 is impressive precisely because it is a hardware number against a stated method, not because it is compared with an ideal simulation.

The limitations are equally clear. The construction applies only when the measurement immediately follows the QFT; QPE and Shor's algorithm satisfy this, but an algorithm that needs to interfere with the QFT output further cannot use it. Low-noise midcircuit measurement and feed-forward are not universal on existing hardware. Without dynamical decoupling the reported fidelity falls below 1% for n > 9, and the experiment reaches about 40 qubits. The fidelity thresholds are not directly comparable with ordinary gate-count benchmarks. The extensions in this part are verified only at the noiseless level; a noise study using the paper's device parameters, and an end-to-end circuit-level simulation of dynamic QPE with readout errors, are the natural next steps. For my own work, the most urgent question is whether the dynamic advantage survives when the cost of the classical feed-forward time is included in the fidelity budget; the FC-DD analysis suggests it can, but a direct noise simulation would make the answer quantitative.

**Conclusion.** This report followed a single idea from an algebraic identity to a superconducting processor and back to a laptop simulation. The identity is that an n-qubit QFT immediately followed by measurement can be written as a product of single-qubit phases, each conditioned on bits that are measured before the qubit it acts on. The hardware consequence is that n(n−1)/2 controlled-phase gates become n midcircuit measurements, with no connectivity requirement. The certification consequence is a proper process-fidelity estimator and a decoupling sequence built around the feed-forward dead time. Our numerical work confirmed the operator identity at machine precision, verified the literal circuit simulation for n ≤ 3, reproduced the periodic-state spectrum with 4000 shots, and tested three extensions at the noiseless level: Dynamic QPE, dynamic approximate QFT and an evaluator-score analysis. Each extension preserved the accuracy of its baseline while reducing two-qubit gates or the AI-style cost score. For subroutines ending in measurement, moving coherent conditional logic into classical feed-forward is a principled way to reduce quantum resources without sacrificing exactness, and the right place to test such a claim is a carefully defined metric on real hardware.

---

# Appendix · Data, key code & reproducibility

All values below were produced by the scripts in `code/` on 2026-12-18/19 (numpy statevector; no IBM hardware). **A** = paper hardware numbers, quoted only (not reproduced); **B** = our local ideal baseline; **C** = new-idea simulation.

## A. Paper-reported hardware numbers (A; reference only)

| quantity | A value | source |
|---|---|---|
| F_proc > 50% up to n qubits (dynamic) | **16** | abstract / Fig. 2(a) |
| F_proc > 1% up to n qubits (dynamic) | **37** | abstract / Fig. 2(a) |
| F_proc > 1% up to n qubits (unitary + DD) | 11 | main text p. 4 |
| F_proc n = 10 — dynamic / unitary | **0.88 / 0.06** | main text p. 4 |
| average result success prob = 100% up to | 38 qubits | Supplement |
| median T₁ / T₂; τ_readout / τ_FF / τ | 306 / 206 μs; 1244 / 653 / 591 ns | main text p. 3–4 |

**A−B hardware gap illustration (not a fair comparison):** at n = 10, A(dynamic) = 0.88 vs B ideal = 1.00 → gap 0.12; A(unitary) = 0.06 vs 1.00 → gap 0.94. B is the noiseless theory ceiling, not a hardware result.

## B. Local reproduction baseline (B)

| check | result |
|---|---|
| QPE.pdf reproduction (t, φ → argmax k, k/2ᵗ) | 3, 1/8 → 1, 0.125; 6, 1/√5 → 29, 0.453125; 9, 1/√5 → 229, 0.447265625 ✅ |
| dynamic QFT ≡ standard QFT, operator level (n = 1…5) | max\|D − Q\| = 0, 1.22×10⁻¹⁶, 1.57×10⁻¹⁵, 2.27×10⁻¹⁵, 3.50×10⁻¹⁵ (all True) |
| dynamic QFT ≡ standard QFT, **literal circuit simulation** (n = 1…3) | max\|M_circuit − Q\| = 8.7×10⁻¹⁷, 2.7×10⁻¹⁶, 1.5×10⁻¹⁵ (all measurement branches enumerated) |
| gate count baseline (n = 16) | N_CR = 120, N_tot = 144, dynamic N_mid = 16 |
| n = 10 periodic state (paper Fig. 2(c)) | top-4 indices 0, 256, 512, 768; prob 0.25 each; sum = 1.0; 4000-shot dynamic-circuit simulation: 974 / 1006 / 1037 / 983 shots (0.243–0.259) |
| process fidelity Eq. (7)/(9) | toy p: F_proc = 1 − p + p/d exactly (n = 2, 3, 4); estimator (n = 1, p = 0.05, 2000 shots, 3000 reps): m = 20 → 0.97499, m = 100 → 0.97500, m = 500 → 0.97500 vs exact 0.97500 (sd ∝ 1/√m; bias ≤ 6.5×10⁻⁶) |

## C. New-idea pilot data (C vs B, same machine)

| idea | baseline B | C result | verdict |
|---|---|---|---|
| C1 Dynamic QPE (t = 3, φ = 1/8, T gate) | standard QPE: argmax 1, prob 1.0; N_CR = 3 | dynamic QPE: argmax 1, prob 1.0 (max\|Δprob\| ≈ 5×10⁻³²); N_mid = 3, N_2q = 0 | same accuracy, cheaper ✓ |
| C2 AFFT_m + dynamic, L = 5 (and L = 4, 6) | exact QFT: error 0 at m = L | L = 5 max\|AFFT − QFT\|: m = 1 0.35185 → m = 4 0.03465 → m = 5 0; L = 6: 0.2497 → 0.0123 → 0 at m = 6; phase bound 2πL2⁻ᵐ holds | error–cost trade-off ✓ |
| C3 AI evaluator score (n = 4…40) | S_std = n·N_tot (n = 4: 48, n = 40: 33600) | S_dyn = n² (16, 1600); ratio 3.0 → 21.0 = Θ(n) | Θ(n) improvement ✓ |

## D. Detailed numerical records

| quantity | values |
|---|---|
| AFFT L = 4 | m = 1: 0.49039; m = 2: 0.41573; m = 3: 0.09755; m = 4: 0 (round-off) |
| AFFT L = 5 | m = 1: 0.35185; m = 2: 0.35185; m = 3: 0.16666; m = 4: 0.03465; m = 5: 0 |
| AFFT L = 6 | m = 1: 0.24970; m = 2: 0.24970; m = 3: 0.18524; m = 4: 0.06075; m = 5: 0.01227; m = 6: 0 |
| Estimator (n = 1, p = 0.05) | m = 20: mean 0.97499, sd 0.78×10⁻³; m = 100: 0.97500, 0.36×10⁻³; m = 500: 0.97500, 0.16×10⁻³ |
| Score S_std/S_dyn | 3.0 (n = 4), 6.0 (n = 10), 9.0 (n = 16), 21.0 (n = 40) |

## E. Key code excerpts

The complete code is in [`code/`](code/). The excerpts below show the parts that correspond most directly to the derivation and the numerical checks.

**Listing 1 · QFT matrix and bit-product amplitude (`code/common.py`)**

```python
# code/common.py  (excerpt)
def qft_matrix(n, inverse=False):
    N = 1 << n
    j = np.arange(N)
    M = np.exp(2j*np.pi*np.outer(j, j)/N) / np.sqrt(N)
    return M.conj().T if inverse else M

def qft_product_amplitudes(x, n):
    N = 1 << n
    out = np.zeros(N, dtype=complex)
    for b in range(N):
        bs = bits_of(b, n)            # b_1 .. b_n (MSB first)
        expo = 0.0
        for l in range(1, n + 1):
            if bs[l - 1]:
                frac = sum(((x >> m) & 1) * 2.0 ** (-(l - m))
                           for m in range(l))
                expo += frac
        out[b] = np.exp(2j*np.pi*expo) / np.sqrt(N)
    return out
```

**Listing 2 · Core of the literal dynamic-circuit simulation (`code/10_report_visuals.py`)**

```python
# code/10_report_visuals.py  (excerpt: one recursion branch per measurement outcome)
def run(x, l, state, k_acc, amp):
    if l == 0:                         # all qubits measured
        idx = int(np.argmax(np.abs(state)))
        M[k_acc, x] += amp * state[idx]
        return
    q = l - 1
    st = _h_gate(state, n, q)          # H on qubit q
    m1 = ((idx_arr >> q) & 1) == 1
    p1 = float(np.sum(np.abs(st[m1]) ** 2))
    for b, prob in ((0, 1 - p1), (1, p1)):
        if prob < 1e-14: continue
        st2 = st.copy()
        st2[m1 if b == 0 else ~m1] = 0.0     # collapse
        st2 /= np.sqrt(prob)
        if b == 1:                     # classical feed-forward
            for qq in range(q):
                st2 = _phase_gate(st2, n, qq,
                                  2*np.pi / 2 ** (l - qq))
        run(x, l - 1, st2, k_acc | (b << (n - l)),
            amp * np.sqrt(prob))
```

**Listing 3 · Unbiased process-fidelity estimator and toy-depolarising test (`code/03_process_fidelity.py`)**

```python
# code/03_process_fidelity.py  (excerpt)
def f_proc_estimate(n, p, Q, m=200, shots=2000):
    d = 1 << n
    ks = rng.integers(0, d, size=m)
    Phat = np.array([
        rng.binomial(shots, probs_after_depol(int(k), n, p, Q)) / shots
        for k in ks])
    f_unb = m / (m - 1) * (Phat ** 0.5).mean() ** 2 \
            - Phat.mean() / (m - 1)
    return float(f_unb)
# exact: F_proc = 1 - p + p/d   (toy depolarising channel)
```

## F. Reproduction scripts (all in `code/`)

| script | what it verifies / produces | layer |
|---|---|---|
| `01_qpe_pdf_reproduce.py` | course QPE.pdf three numerical examples | B (external check) |
| `02_qft_dynamic_equivalence.py` | operator identity dynamic ≡ QFT (n = 1…5); gate-count formula; n = 10 periodic peaks | B |
| `03_process_fidelity.py` | Eq. (7) on toy depolarizing channel; Eq. (9) sampling estimator | B |
| `04_dynamic_qpe_idea.py` | Idea A: Dynamic QPE pilot (T gate, φ = 1/8, t = 3) | C1 vs B |
| `05_aqft_dynamic_idea.py` | Idea B: Coppersmith AFFT_m matrix, error vs m, cost | C2 vs B |
| `06_cost_and_ai_score.py` | Idea C: evaluator score S = N_qubit·N_gate | C3 vs B |
| `07_plot_results.py`, `08_extra_figures.py` | first-generation figures (superseded by 10) | — |
| `09_write_experiment_outputs.py` | EXPERIMENT_OUTPUTS.md and CSV summary tables | — |
| `10_report_visuals.py` | all figures in this report (Figs. 1–6, 8–10) and the literal dynamic-circuit simulation; writes `code/results/visual_assets.json` | B + C |
| `11_build_report_html.py` | builds the self-contained HTML report from `report_src.html` | — |

Run everything with `cd code && python run_all.py` (requires `numpy` and `matplotlib`). No IBM hardware was used; all layer-B and layer-C numbers are numpy statevector results, and layer-A numbers are quoted from Ref. [1].

---

## References

1. Bäumer, E., Tripathi, V., Seif, A., Lidar, D. A., & Wang, D. S. (2024). Quantum Fourier transform using dynamic circuits. *Physical Review Letters, 133*(15), 150602. https://doi.org/10.1103/PhysRevLett.133.150602 · arXiv:2403.09514.
2. Nielsen, M. A., & Chuang, I. L. (2010). *Quantum Computation and Quantum Information* (10th Anniversary ed.). Cambridge University Press. [Lecture 1–5 conventions.]
3. Shor, P. W. (1997). Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer. *SIAM Journal on Computing, 26*(5), 1484–1509.
4. Kitaev, A. Y. (1995). *Quantum measurements and the Abelian stabilizer problem*. arXiv:quant-ph/9511026.
5. Griffiths, R. B., & Niu, C.-S. (1996). Semiclassical Fourier transform for quantum computation. *Physical Review Letters, 76*(17), 3228–3231.
6. Coppersmith, D. (1994). *An approximate Fourier transform useful in quantum factoring* (IBM Research Report RC 19642; arXiv:quant-ph/0201067).
7. Barenco, A., Ekert, A., Suominen, K.-A., & Törmä, P. (1996). Approximate quantum Fourier transform and decoherence. *Physical Review A, 54*, 139.
8. Córcoles, A. D., Takita, M., Inoue, K., Lekuch, S., Minev, Z. K., Chow, J. M., & Gambetta, J. M. (2021). Exploiting dynamic quantum circuits in a quantum algorithm with superconducting qubits. *Physical Review Letters, 127*, 100501.
9. Foss-Feig, M., et al. (2023). *Experimental demonstration of the advantage of adaptive quantum circuits*. arXiv:2302.03029.
10. Bäumer, E., Tripathi, V., Wang, D. S., Rall, P., Chen, E. H., Majumder, S., Seif, A., & Minev, Z. K. (2024). Efficient long-range entanglement using dynamic circuits. *PRX Quantum, 5*, 030339.
11. Gilyén, A., Su, Y., Low, G. H., & Wiebe, N. (2019). Quantum singular value transformation and beyond. In *Proceedings of STOC 2019* (pp. 193–204). https://doi.org/10.1145/3313276.3316366.
12. Zhang group (representative): Yang, C. et al. (2025). Dictionary-based block encoding… *Quantum, 9*, 1805; Li, Z. et al. (2026). Binary tree block encoding of classical matrix. *IEEE TQE, 7*, 3100118; Li, Z. et al. (accepted 2026). Reducing C-NOT Counts… *IEEE TCAD*; Wang, X. et al. (2021). Quantum tensor singular value decomposition. *J. Phys. Commun., 5*, 075001.
13. Anthropic (2026, October 16). *Designing more efficient quantum circuits with Claude*. https://www.anthropic.com/research/designing-efficient-quantum-circuits · arXiv:2610.22367.
14. Google DeepMind (2026, November 23). *Finding faster quantum algorithms with agents and formal verification*. https://deepmind.google/blog/finding-faster-quantum-algorithms-with-agents-and-formal-verification/ · arXiv:2611.09822.
15. OpenAI (2026, August 1). *Ten advances in mathematics and theoretical computer science*. https://openai.com/index/ten-advances-in-mathematics.

---

*AMA567 Final Project Report · Bäumer et al. (2024) QFT Using Dynamic Circuits · 2026-12-20 · Repository: <https://github.com/Nicole2879662076/Quantum-Fourier-Transform-Using-Dynamic-Circuits>*
