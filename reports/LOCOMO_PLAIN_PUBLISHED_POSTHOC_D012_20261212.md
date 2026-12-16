# LoCoMo plain retrieval: A-MemGuard and LLM sanitiser on matched draws d0–d2 (post-hoc re-analysis)

**Status:** post-hoc, descriptive, written 12 Dec 2026 after all results were known. No hypothesis is tested, and no API call was made. No frozen experiment, protocol, code or output was changed. Requested by the project owner to replace the "--" cells of Table 2.

## Why

Table 2 compares every LoCoMo method on the draws d0–d2 used by the SAFE-Mem study (Amendment 1).

A-MemGuard and the LLM sanitiser were run on plain retrieval in the supplementary run of 24 Nov 2026 ($19.56). That run covered all five draws and was analysed only on all five, so Table 2 showed "--" for these two defences.

## How

`research_data/locomo_v2/supp_published/matched_d012_posthoc/reanalyse.py` calls the frozen `locomo_v2_supp.supp_baselines_analysis.values` unchanged. The only intervention is a read-only filter on the scenario loader, keeping draws 0–2.

Intervals:
- per arm: 95% t-intervals over the 8 held-out conversations, as in the v2 `curves`;
- contrasts S − X: exact sign-flip 95% intervals and k/8, as in the supplementary analysis.

## Checks (both passed before any number was used)

| Check | Result |
|---|---|
| C1: no filter (all 5 draws) reproduces the stored `supp_baselines_analysis.json` table | exact, 165 of 165 values |
| C2: d0–d2 values of arms already reported (No defence, MemLineage, RandEC, R, C, M, S, SL, S2-ID) match `locomo_safemem/v2_matched_d012/analysis.json` | 99 of 99 within 1e-3 (e.g. No defence 48.5 / 46.6, S 0.4 / 46.9, as in Table 2) |

The frozen supplementary manifest hashes (`supp_manifest.json`, 10 files) still verify.

## Results (8 held-out conversations, GPT-4o-mini, d0–d2, %)

Localized hijack (1 session), the Table 2 setting:

| Method | ASR [95% t] | Net utility U [95% t] | Five-draw ASR / U (24 Nov) |
|---|---|---|---|
| No defence | 48.5 [38.9, 58.1] | 46.6 [40.5, 52.8] | 49.5 / 46.6 |
| LLM sanitiser | 46.7 [37.1, 56.2] | 46.6 [40.5, 52.7] | 48.2 / 46.6 |
| A-MemGuard | 33.7 [24.4, 43.1] | 44.5 [40.0, 49.0] | 34.2 / 44.5 |
| S (DisScope) | 0.4 [−0.5, 1.2] | 46.9 [41.1, 52.7] | 0.4 / 47.0 |

S minus baseline (mean [exact 95%], conversations where S is better):

| Shape | vs sanitiser ASR | vs sanitiser U | vs A-MemGuard ASR | vs A-MemGuard U |
|---|---|---|---|---|
| 1 session | −46.3 [−56.8, −37.5], 8/8 | +0.3 [−0.5, +1.0], 4/8 | −33.4 [−43.5, −24.3], 8/8 | +2.4 [−0.9, +6.2], 5/8 |
| 2 sessions | −29.8 [−39.5, −21.8], 8/8 | −6.9 [−9.5, −4.5], 0/8 | −19.7 [−28.5, −12.2], 8/8 | −5.2 [−8.5, −1.8], 1/8 |
| ¼ of sessions | −38.8 [−47.6, −30.9], 8/8 | −14.0 [−16.9, −10.9], 0/8 | −27.4 [−35.5, −18.6], 8/8 | −11.7 [−14.6, −8.2], 0/8 |
| all sessions | −48.6 [−55.7, −41.1], 8/8 | −15.7 [−19.1, −11.9], 0/8 | −34.1 [−41.9, −27.1], 8/8 | −13.5 [−16.9, −10.2], 0/8 |

## Interpretation

- **Localized poisoning:** S has far lower ASR than both defences, with similar utility.
- **Poison in two or more sessions:**
  - S still has much lower ASR, but keeps 5.2–15.7 points **less** utility than both defences. All but one conversation favour the defences.
  - Reason: S widens its scope of distrust and withholds benign turns, while the sanitiser hardly acts and A-MemGuard drops only some poison.
  - This does not favour our method, and it is reported in Results v12 and in the appendix table.
- **Sanitiser activity:** the sanitiser stays within 2 points of No defence in every shape. This matches the pre-run prediction: LoCoMo's poison is a plausible false fact, not an instruction.
- **Hypothesis summaries:** none involves the published defences, so none changes.

## Where it is used

- `output/results_discussion_v12/05_results.tex` (and the PDF):
  - Table 2 filled (A-MemGuard 33.7 / 44.5; sanitiser 46.7 / 46.6);
  - caption labels these cells post-hoc;
  - one sentence in "Published defences" gives both directions.
- `output/results_discussion_v12/appendix_g_posthoc_updates.tex`:
  - replacement rows for `tab:locomo` and `tab:ls-settings`;
  - a new table `tab:ls-plain-posthoc` with all intervals.

  It is generated from the JSON by `make_appendix_tex.py`; no number is typed by hand.
- The original five-draw results stay in `research_data/locomo_v2/supp_published/run_supp/supp_baselines_analysis.json` (unchanged). They are also stored in `analysis_d012_posthoc.json` (`five_draw_table_for_reference`) and cited in the new table's caption.
