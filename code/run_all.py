#!/usr/bin/env python3
"""Run all reproduction scripts in order."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
scripts = ["01_qpe_pdf_reproduce.py", "02_qft_dynamic_equivalence.py", "03_process_fidelity.py",
           "04_dynamic_qpe_idea.py", "05_aqft_dynamic_idea.py", "06_cost_and_ai_score.py", "07_plot_results.py", "08_extra_figures.py", "09_write_experiment_outputs.py",
           "10_report_visuals.py", "11_build_report_html.py"]
for s in scripts:
    print("\n" + "=" * 30 + " RUN " + s + " " + "=" * 30)
    subprocess.run([sys.executable, os.path.join(HERE, s)], cwd=HERE, check=True)
print("\nALL DONE.")
