# P0 fixes for the ICML paper (12 Dec 2026)

Fixes from the ICML review of `paper_merged_20261202_locomo_v9.pdf`. No paid calls; no method, protocol or frozen code changed.

**Blocker:** the LaTeX source of v9 is not in the repo or Downloads. The newest source is `output/paper_merged_20261202_locomo_v6/` (now in the working tree after merging `main`). v9 contains real edits that v6 lacks: Related Work rewritten, a new Figure 2 (provenance hierarchy + decision tree), Setup reworded and intro limits shortened. Rebuilding from v6 would lose them. **The fixes below are therefore written as find → replace edits against the v6 file names, to apply to the v9 source when it arrives.** A clean rebuild also removes the hidden duplicate text layer (pp. 6–7, 23, 25, 30).

## Contents

| File | P0 item |
|---|---|
| `fig13_locomo_tradeoff/` | Figure 13 regenerated with the paper's names (same data and points; `make_fig13.py`) |
| `appendix_locomo_plain_retrieval.tex` | New appendix describing the pre-planned LoCoMo plain-retrieval protocol (missing from the paper) |
| `published_defence_flag_rates.md` | How often each published defence acts (from the v2 answer journal) |
| this README | Text fixes to apply to the v9 source |

## Text fixes (find → replace), file names as in v6

| # | File | Find | Replace |
|---|---|---|---|
| 1 | `a_b_proofs_ledger.tex` (≈l. 89) | `In the workload a context is a source channel (six of them) and a batch is a delivery of four items.` | `In the workload each group has two contexts (source channels drawn from six MPBench domains) shared by its three external contributors, and a batch is one delivery of four items (two for the unrelated contributor).` |
| 2 | `a_b_proofs_ledger.tex` (≈l. 190) | `one pre-registered operating point` | `one operating point fixed in the frozen protocol` |
| 3 | `a_b_proofs_ledger.tex` (≈l. 203) | `pre-registered rule` | `frozen rule` |
| 4 | `g_locomo_safemem.tex` (Table 34 caption) | `pre-registered validity checks` | `validity checks fixed in the frozen protocol` |
| 5 | `g_locomo_safemem.tex` (≈20 places) | `Original SAFE-Mem` | `SAFE-Mem` (keep `\armStatic{}` where the row means "No defence") |
| 6 | `g_locomo_safemem.tex` header comment | `S on LoCoMo` | `DisScope on LoCoMo` |
| 7 | `06_statements.tex` | `[Authors: confirm this statement and add any other AI use before submission.]` | delete after the authors confirm |
| 9 | Figure 2 source (v9 only) | `Pen(x)`, `score − λ · Pen` | `D(x)`, `score − λD(x)` (match Equation (3)) |
| 10 | Captions/headers in §5, App. E, App. G | `post-hoc` tag (e.g. Fig. 4 caption, `post-hoc · answer`) | `designed after the first results` in prose; drop the tag in table/figure headers |
| 11 | `e_additional_results.tex` §E.4 title, Table 20 | `S2 Candidates`, `S2 candidates` | `DisScope-Gate candidates` |
| 12 | `g_locomo_safemem.tex`, Table 26 caption | `MPBench (Option B, GPT-4o-mini, …` | `MPBench (protocol v2, GPT-4o-mini, …` |
| 13 | §4 Methods or App. D.3 (add one sentence) | — | `RandEC flagged no retrieved memory in any localized probe (0 of 840; Appendix …): its classifier targets harmful requests, and the planted memories are not phrased as requests. The LLM sanitiser and MemLineage acted only on attack probes (17 and 22 of 96).` |
| 14 | §4 or new App. (add) | — | `\input{sections/appendix_locomo_plain_retrieval}` + a pointer from Section 4: `LoCoMo setup: Appendix~\ref{app:locomo-plain}.` |
| 15 | Abstract / §1 contributions (optional wording) | `blocks every scored attack and keeps strict utility at 91.0%` | keep, but move `in a layout where every scored attack shares a batch with audited ones` directly after it (already in the abstract; add the same clause in §1) |

## Figures still to regenerate (no script in the repo)

Figs. 7 (`heldout_main.pdf`), 10 (`dev_adaptive_forest.pdf`), 11 (`dev_sweep_exposure_wide.pdf`) and 12 (`dev_ablation_forest.pdf`) were added as finished PDFs by the teammate (commit `d237224`, 27 Nov). They show the old names (`Static R C M S`, `S − C`, `S2-ID`, `SL`). **Their plotting scripts are needed** (or permission to redraw them from the values in Tables 10, 17, 18, 21; Fig. 11 needs per-method values that are not in any table).
