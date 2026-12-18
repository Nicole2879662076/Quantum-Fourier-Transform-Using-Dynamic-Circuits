# A / B / C 实验框架（重梳理）

> 回答：哪些是论文数据、哪些是我们复现的数据、哪些是新 idea 数据；谁和谁能公平比较。

## 三层数据

- **A = 原论文的硬件参照（outside reference，不可复现）**
  - 来自 Bäumer et al. 2024：IBM `ibm_kyiv` 127-qubit 的实测阈值/数字。
  - 已抄录在 `results/paper_reported_numbers.csv`（F_proc>50%→n≤16；>1%→n≤37；n=10 dynamic 0.88 vs unitary 0.06 等）。
  - 只能引用，不能当作“我们跑出来的”；与 B 相比的差 = **硬件实现差距**，不是算法对错。
- **B = 我们本地复现 / 基线（same computer, ideal/controlled）**
  - 所有代码用同一个 numpy statevector，输入、shots、seed、metric 都可控。
  - B 是被比较的**基线**：标准 unitary QFT / 标准 unitary QPE 的理论数值（若需要，也可加上统一 toy-noise。见 03）。
- **C = 新 idea（same computer, same simulator as B）**
  - C 与 B 只在“新 idea 的那一步”不同；因此 `C − B` 是**公平的因果比较**。
  - C 包含：C1 Dynamic QPE、C2 AFFT+dynamic、C3 AI-evaluator score。

## 一句话逻辑

> A 是“人家真机上的成绩单”；B 是“同一套公式在没有噪声时的上限/基线”；
> C 是“在同一台电脑、同一套设置下，新 idea 相对 B 有没有改进”。
> **B↔C 可做严格对比；A↔B 只做“现实 vs 理想”的差距参考，不能当公平对照。**

## 对应的表 / 文件

| 级 | 表 id | 数据列骨架 | 来源 | 可比性 |
|---|---|---|---|---|
| A | A1 硬件阈值 | `quantity \| paper_value \| source` | `results/paper_reported_numbers.csv` | 只引用，不与 B 逐点对比 |
| A | A2 器件参数 | `T1,T2,gate err,readout,τreadout,τFF` | 同上 | 只引用 |
| B | B1 QFT 等价性 | `n \| max|D−Q| \| allclose \| N_CR \| N_tot \| N_mid` | 02 输出 | 精确复现理论值；B=ideal 基线 |
| B | B2 n=10 周期态 | `k \| 理想=QFT=dynamic 概率`（0,256,512,768 各1/4） | 02 → periodic10_probs | 复现论文 Fig.2(c) 的图意 |
| B | B3 QPE.pdf 案例 | `t \| φ \| argmax \| p/2^t`（1;29;229） | 01 → qpe_pdf_check.json | 对 QPE.pdf（课程附件）而非论文 |
| B | B4 F_proc 公式验证 | `n \| p \| F_proc(Eq1) \| estimator mean/sd` | 03 → process_fidelity_demo.json | 公式自洽（toy 噪声） |
| B | B5 基线成本 | `n \| N_CR \| N_tot \| S_std=Nq*Ng` | 02/06 → cost_score.json | 标准 unitary 基线 |
| C | C1 Dynamic QPE | `t \| φ \| B:argmax,prob \| C:argmax,prob \| B:N_CR \| C:N_mid` | 04 → dynamic_qpe_idea.json | **C vs B 同机对称对比** |
| C | C2 AFFT+dynamic | `L \| m \| max|AFFT−QFT| \| phase err \| bound 2πL2^−m \| terms` | 05 | **与 B 的精确 QFT 比较** |
| C | C3 AI score | `n \| S_std \| S_dyn \| ratio` | 06 → cost_score.json | B vs C 的 score 对比 |

## 每类能得到什么结论

### A ↔ B：只给“现实 vs 理想”的 gap（不作为实验对照）
- 例：n=10：A 的 dynamic F_proc = 0.88（论文），B 的理想 = 1.00 ⇒ gap ≈ 0.12（=硬件/噪声代价）。
- A 的 unitary = 0.06，B 的 unitary 理想 = 1.00 ⇒ gap 0.94（更能体现 DD 才把 unit 拉回 6%）。
- 结论写法：“论文报告了 hardware 层的 F_proc；我们的 noiseless B 是理论天花板；二者差是 hardware gap，**不是** 我们的复现存伪。”
- 不能拿 A 与 C 直接拼：A 是刚体硬件+FC-DD；C 是 simulation。

### B ↔ C：严格同机对比，新 idea 有没有用
- C1 Dynamic QPE vs B 标准 QPE（同 t,φ）：
  - 期望 `argmax` 一样、prob 一样（noiseless）→ **accuracy 无损**；
  - 成本：`N_CR=t(t−1)/2 →0`、`N_mid=t` → **cost 降** ⇒ 新 idea 有 положительный effect (= “same accuracy, cheaper”).
  - 若加同 toy noise：`F_proc(C) ≥ F_proc(B)` 会比较（需跑）。
- C2 AFFT+dynamic vs B 精确 QFT：
  - m=L 时误差 0（与 B 相同）；m 小 → max|AFFT−QFT| ↑（可算）而 terms ↓ → **trade-off curve**；
  - “是否有效” 取决于目标 ε：选 m=log2L+log1/ε 使其误差≤ε 且成本↓。
- C3 AI score：`S_dyn/S_std = Θ(1/n)`（i.e. `S_std/S_dyn=Θ(n)`）→ **evaluator obj 大幅改善**，支撑“AI 会选中 dynamic 电路”猜想。

## 重排后的实验一句话

| 实验 | 原来叫法 | 在新框架里的意义 |
|---|---|---|
| `01_qpe_pdf_reproduce` | 复现 | **外部课程核对**（不是论文实验），验证 QPE 工具链 |
| `02_qft_dynamic_equivalence` | 复现 | **B 的核心**：验证论文的代数核心（QFT=Dyn），并给出 B 的 gate count 基线 |
| `02` n=10 周期态 | 复现 | B 的 qualitative 复现论文 Fig.2(c) |
| `03_process_fidelity` | 复现 | B 的公式自检（度量本身） |
| `04_dynamic_qpe_idea` | 新 idea A | **C1 vs B**（标准 QPE）：same accuracy, cheaper ⇒ 有效 |
| `05_aqft_dynamic_idea` | 新 idea B | **C2 vs B**（精确 QFT）：error-cost tradeoff |
| `06_cost_and_ai_score` | 新 idea C | **C3 vs B**（cost objective）：Θ(n) 改善 |
| `paper_reported_numbers.csv` | (新) | **A**：只引用，用来算 A−B 的 hardware gap |
