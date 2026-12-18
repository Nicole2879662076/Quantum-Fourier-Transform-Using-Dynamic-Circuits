# AMA567 Final Project · 复现 / 补充实验代码

> 先看 [`EXPERIMENT_FRAMEWORK.md`](EXPERIMENT_FRAMEWORK.md)：把数据按 **A=论文硬件参照 / B=本地复现基线 / C=新 idea** 三层重梳；B↔C 同机严格对比，A↔B 只看 hardware gap。

对应 `../project/outline.html` 的「核心实验」与「新 idea 实验」。

## 先回答：要不要复现？需要 python 代码吗？
**要，但分清「能复现」和「只能补充说明」。** 本机没有 IBM 127-qubit `ibm_kyiv` 硬件，所以原论文的
**硬件阈值实验不可原样复现**（只能引用原文数字）；其余数学/数值部分都可以用 numpy 完整复现/验证。

| 类别 | 复现内容 | 脚本 |
|---|---|---|
| ✅ QPE.pdf 原样复现 | t=3, φ=1/8 → |001⟩ (p/2^t=0.125)；φ=1/√5: t=6→29(29/64), t=9→229(229/512) | `01_qpe_pdf_reproduce.py` |
| ✅ 核心公式 | QFT 乘积式 ⇒ dynamic QFT 算子 == 标准 QFT（n=1..5 暴力核对）; n=10 周期态 → 4 峰各 1/4（论文 Fig.2(c)） | `02_qft_dynamic_equivalence.py` |
| ✅ 核心公式 | 门数式 N_CR=n(n−1)/2、N_tot=n(n+1)/2+⌊n/2⌋=O(n²) vs dynamic n 次中测量、0 二比特门 | `02` & `06` |
| ✅ 论文新公式 | process fidelity Eq.(1) & unbiased estimator Eq.(2)（toy depolarizing 通道演示） | `03_process_fidelity.py` |
| ✅ 新 idea A | Dynamic QPE（Lecture 5 Ex4 的 T gate, φ=1/8, t=3）→ 结果 |001⟩，同 distribution | `04_dynamic_qpe_idea.py` |
| ✅ 新 idea B | Coppersmith AFFT_m 的矩阵公式 + 与 dynamic 的合并门数 | `05_aqft_dynamic_idea.py` |
| ✅ AI 评分 | Anthropic-2026 evaluator 的 S=N_qubit×N_gate: 标准 Θ(n³) → dynamic Θ(n²) | `06_cost_and_ai_score.py` |
| ❌ 不能复现 | IBM 硬件 F_proc 阈值曲线、FC-DD 的实测（需量子硬件） | 见 `results/paper_reported_numbers.csv`（引用原文数字） |

## 运行
```bash
cd /home/wsy/1220ddl/code
python run_all.py            # 依序跑 01→09，约几秒
# 或单独
python 01_qpe_pdf_reproduce.py
```
依赖：`numpy`, `matplotlib`（见 requirements.txt；系统 miniforge 已有）。
所有结果写 `results/`（JSON/CSV/PNG）＋ 本目录 `EXPERIMENT_OUTPUTS.md`（数据图表结论汇总）。

## 与报告章节的对应
- **Part 1.3 核心公式推导** → `02_qft_dynamic_equivalence.py`（乘积式→dynamic 算子的数值验证），`03_process_fidelity.py`（Eq.1/2）
- **Part 1.4 核心实验** → 无法复现 IBM；用 `results/paper_reported_numbers.csv`（原文数字）＋ `02` 的 n=10 Fig.2(c) 理想态四峰
- **Part 3 新 idea 实验** → `04` dynamic QPE（Idea A）、`05` AFFT+dynamic（Idea B）、`06` AI score（Idea C）
- **QPE.pdf 参考**（Lecture5 的 Mathematica notebook） → `01_qpe_pdf_reproduce.py` 逐值对照

## files
- `common.py` — QFT matrix / product form / dynamic operator / qpe state / periodic state 工具
- `01_qpe_pdf_reproduce.py` — 复现 `/home/wsy/1220ddl/QPE.pdf`
- `02_qft_dynamic_equivalence.py` — 论文核心代数
- `03_process_fidelity.py` — F_proc 公式与 estimator（toy noise）
- `04_dynamic_qpe_idea.py` — 新 idea A Dynamic QPE
- `05_aqft_dynamic_idea.py` — 新 idea B AFFT_m + dynamic
- `06_cost_and_ai_score.py` — 成本公式 & Anthropic evaluator score
- `07_plot_results.py` — 画 2 张基础图
- `08_extra_figures.py` — 画 gate-count 曲线 / AFFT error 曲线
- `09_write_experiment_outputs.py` — 汇总生成 `EXPERIMENT_OUTPUTS.md` + CSV 表
- `10_report_visuals.py` — 生成报告全部新图（PNG→`../project/figures/`，矢量 PDF→`../report/figures/`）与 `results/visual_assets.json`
- `11_build_report_html.py` — 把 `../project/report_src.html` 中的图以内嵌 base64 方式打包为自包含的 `../project/report.html`
- `run_all.py` — 一键运行（01→11）
- `results/paper_reported_numbers.csv` — 原论文 hardcoded 数字（引用用）
