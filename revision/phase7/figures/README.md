# Relabelled appendix figures (paper v10, 26 Dec 2026)

Relabelled copies of the scripts behind the 13 appendix figures that still showed old names (DisScope, "ours",
tau, Xu, Xall, rho). The original scripts are left untouched: three are frozen files in this repository, and four
lived in `output/p0_fixes_20261212/`, which commit `0927d07` removed from the working tree
(`git show 0927d07^:output/p0_fixes_20261212/<path>` recovers them).

| Copy | Original | Figures |
|---|---|---|
| `make_results_figs_v10.py` | `output/p0_fixes_20261212/fig8c_amemguard/make_results_figs.py` | `fig_localized`, `fig_spread`, `fig_adaptive` |
| `make_fig13_v10.py` | `output/p0_fixes_20261212/fig13_locomo_tradeoff/make_fig13.py` | `locomo_safemem_tradeoff` |
| `make_figs_7_10_12_v10.py` | `output/p0_fixes_20261212/figs_7_10_12/make_figs_7_10_12.py` | `heldout_main`, `dev_adaptive_forest`, `dev_ablation_forest` |
| `make_fig11_v10.py` | `output/p0_fixes_20261212/figs_7_10_12/make_fig11.py` | `dev_sweep_exposure_wide` |
| `fig_pareto_v2_v10.py` | `research_data/decision_level_novelty_20261217/fig_pareto_v2.py` | `fig_pareto_v2` |
| `falseflag_report_v10.py` | `scripts/falseflag_report.py` | `fig_falseflag` |
| `audit_coverage_report_v10.py` | `scripts/audit_coverage_report.py` | `fig_security`, `fig_utility_key`, `fig_model_check` (also its other outputs) |

Every copy takes `--out DIR` and `--plain-labels` (the v10 names and words for symbols), and `--creation-date T`, which
stores the naive local time `T` as the PDF CreationDate. Matplotlib otherwise stores the clock time, so this option
exists only to check byte identity. `make_results_figs_v10.py` also takes `--check-tex FILE`, which asserts the plotted
values against `tab:main` in that file.

## Byte-identity check (run from the SAFE-Mem root with `.venv/bin/python`, matplotlib 3.11.1)

Without `--plain-labels`, each copy reproduces its v8 figure byte for byte with these creation times (local, UTC+4):

| Figure | `--creation-date` |
|---|---|
| `fig_localized`, `fig_spread`, `fig_adaptive` | `2026-12-12T23:01:00` |
| `locomo_safemem_tradeoff` | `2026-12-12T21:43:25` |
| `heldout_main`, `dev_adaptive_forest`, `dev_ablation_forest` | `2026-12-12T21:49:48` |
| `dev_sweep_exposure_wide` | `2026-12-12T21:51:31` |
| `fig_falseflag` | `2026-12-13T16:06:59` |
| `fig_security` / `fig_utility_key` / `fig_model_check` | `2026-12-13T11:19:04` / `:05` / `:06` |

Checked on 26 Dec 2026: 12 of 13 PDFs are byte-identical to `drafts/paper_v8_20261225`. The exception is
`fig_pareto_v2`, which v8 drew with matplotlib 3.10.8; with 3.11.1 the bytes differ, and a render at 144 dpi shows the
same panels, points and text (differences are anti-aliasing and a 1-pixel shift).

## v10 figures

    P=.venv/bin/python; F=revision/phase7/figures; V=../drafts/paper_v10_20261226
    $P $F/make_results_figs_v10.py --plain-labels --out $V/results --check-tex $V/sections/m_auditors.tex
    $P $F/make_fig13_v10.py --plain-labels --out $V/figures/appendix
    $P $F/make_figs_7_10_12_v10.py --plain-labels --out $V/figures
    $P $F/make_fig11_v10.py --plain-labels --out $V/figures
    $P $F/fig_pareto_v2_v10.py --plain-labels --out $V/figures/decision_level
    $P $F/falseflag_report_v10.py --plain-labels --out $V/figures/batchwide
    $P $F/audit_coverage_report_v10.py --plain-labels --out $V/figures/audit_coverage

These commands also write PNG copies (and, for the audit-coverage script, its other figures and `report_tables.md`).
The v10 paper folder keeps only the PDFs it includes.
