# Revision Step 1: evidence audit and the strong batch baselines

*25 Dec 2026. Plan: `DisScope_ICML_Weak_Accept_Plan.md`, Prompt 1. Manuscript: `Paper_draft_v6_20261225.pdf` (text-identical, all 54 pages, to a fresh build of `safe-mem-paper/`). No model call, no new run, no method change. Every number below was recomputed from stored artifacts by the scripts named.*

## 1. Commands (SAFE-Mem root)

```
PYTHONHASHSEED=0 PYTHONPATH=src:scripts .venv/bin/python revision/step1_baselines.py   # dev, 6 policies x 4 auditor types (20 s)
python3 revision/step1_verify_tables.py                                                  # Tables 1, 44, 45 against their sources
python3 revision/step1_make_tables.py                                                    # table_baselines.{tex,md}
```

`step1_baselines.py` reuses the exact row reader, group index, cell list, auditor-type mapping (`s_phase_analysis.regime`), group weights and paired group bootstrap of `scripts/s_phase_analysis.py`, and only adds the B-tau and Record-only columns that the stored runs already contain.

## 2. Provenance check of the manuscript numbers

| Manuscript item | Source | Evidence status | Check |
|---|---|---|---|
| Table 1 (locked test, localized, ASRJ/ASRT/Us/key U) | `research_data/controlled_workload_stage3_test_v4_20261108/analysis.json` | **confirmatory** (protocol v1, run once, 24 groups, GPT-4o-mini) for No defence, Record-only, Context-wide, Contributor-wide, DisScope | 16/16 values match. ASRJ 74/96, ASRT 59/96, Us 546/600 vs 395/600. "key U" is the *non-strict* utility of A's same-context other batch (90.5 vs 12.5); H1 +78.0 = 90.5 − 12.5 |
| Table 2 (loss L by auditor type, 134 cells) | `research_data/s_phase_dev_20261223/analysis.json` (`by_regime`), rebuilt from R2/R3/aware/s_phase journals | exploratory, 8 dev groups, retrieval, author-chosen cells | 15/15 values match |
| §7.2 text: DisScope vs B-1 +19.5 [17.5, 21.0] random, +19.8 [16.3, 23.2] detector, B-1 lower loss by 10.2 [9.0, 11.3] over 134 cells | same | exploratory | all match (Xu contrasts; L contrast) |
| §7.2 text: "DisScope beats B-1 by 7.8 points" (true verdicts), "lead grows to 13.6" (false flags) | same | exploratory | **rounding slip:** the paired difference is 7.9 [6.5, 9.0] and 13.7 [12.8, 14.6]; the text subtracts the rounded table entries. Use 7.9 and 13.7 |
| Table 43 (batch-only, dev, 17 cells) | `research_data/batchwide_dev_20261213/analysis.json` | post-hoc, retrieval only | not re-checked cell by cell (same scripts as Table 44) |
| Table 44 (batch-only on the 24 locked-test groups) | `research_data/batchwide_test_20261213/analysis.json` | **post-hoc**, retrieval only. The locked test fixed neither B-1, B-tau nor the false-flag cells | 60/60 values match |
| Table 45 (batch-only rules at the answer level) | `analysis_20261220/answer_level_batchonly.json` (prompt-matched to protocol-v2 recorded answers) | **post-hoc, answer level by exact prompt matching**, not executed | 72/72 values match. Coverage < 100% exactly where the text says: localized ASRJ 95/96 for DisScope, B-tau, B-1 (both models); Haiku distributed B-tau 92/96 attack and 599/600 utility probes. Other cells (uninformative, fp1) are only partly covered and are not reported, correctly |
| Content-filter baseline (App. L, Table 48) | `research_data/contentfilter_test_20261213/REPORT.md` | post-hoc, retrieval only; eta* = 0.7 chosen on dev before the test | exists; no new baseline needed (see §5) |

## 3. The compact comparison (`table_baselines.md` / `.tex`)

**(a) 24 locked-test groups, retrieval level (post-hoc for B-tau, B-1 and the false-flag cell), %:**

| Rule | Localized Xu / Xf | Distributed Xu / Xf | Localized + 1 false flag Xu / Xf / B |
|---|---|---|---|
| Record-only | 76.0 / 91.0 | 76.0 / 91.0 | 76.0 / 91.0 / 91.7 |
| Context-wide | 0.0 / 65.8 | 0.0 / 65.8 | 0.0 / 65.8 / 91.7 |
| B-tau | 0.0 / 91.0 | 72.9 / 91.0 | 0.0 / 91.0 / 91.6 |
| B-1 | 0.0 / 91.0 | 0.0 / 65.8 | 0.0 / 77.5 / 69.2 |
| DisScope | 0.0 / 91.0 | 0.0 / 65.8 | 0.0 / 91.0 / 91.6 |

Paired (24 groups): DisScope − B-1 is exactly 0 on localized and distributed; after one false flag DisScope keeps +22.4 [21.1, 23.6] points of the innocent contributor's useful facts and +13.4 [12.7, 14.1] of Xf. DisScope − B-tau on distributed: Xu −72.9 [−82.3, −61.5], Xf −25.2 [−26.7, −23.3]. Uninformative cell (Table 44): B-1 exposes 12.5 [6.2, 19.8] points fewer attacks than DisScope at 16.5 [11.2, 22.0] points lower Xf.

Answer level (Table 45, prompt-matched, post-hoc): B-1 and DisScope give identical ASRJ/Us/U in both placements and both answer models.

**(b) 8 development groups, mean L = Xu + (1 − Xf), points (exploratory; equal-weight mean over author-chosen cells):**

| Auditor (cells) | Record-only | Context-wide | Contrib.-wide | B-tau | B-1 | DisScope | Gate: B-1 − B-tau | Scope: DisScope − B-tau | DisScope − B-1 |
|---|---|---|---|---|---|---|---|---|---|
| Finds attacks, true (10) | 104.4 | 33.0 | 33.0 | 51.3 | 26.8 | **19.0** | −24.4 [−25.9, −22.2] | −32.3 [−34.9, −28.7] | −7.9 [−9.0, −6.5] |
| Finds attacks, false flags (24) | 104.4 | 43.2 | 62.2 | 42.7 | 37.4 | **23.8** | −5.2 [−7.5, −2.5] | −18.9 [−20.7, −16.1] | −13.7 [−14.6, −12.8] |
| Random audits (60) | 105.3 | 102.8 | 93.6 | 97.9 | **78.6** | 96.5 | −19.3 [−20.9, −17.5] | −1.4 [−2.0, −0.9] | +17.9 [+16.1, +19.3] |
| Detector-guided (40) | 104.2 | 100.1 | 91.2 | 96.3 | **77.1** | 94.7 | −19.2 [−22.7, −15.5] | −1.6 [−3.2, −0.5] | +17.5 [+14.1, +20.6] |
| All 134 cells | 104.7 | 86.1 | 82.8 | 84.1 | **66.9** | 77.1 | −17.1 [−18.8, −15.5] | −6.9 [−7.9, −6.1] | +10.2 [+9.0, +11.3] |

Xu and Xf for every entry are in `step1_baselines.json` (e.g. true verdicts: B-1 Xu 14.5 / Xf 87.7; DisScope 0.0 / 81.0; random audits: B-1 68.5 / 89.9; DisScope 88.0 / 91.5).

Identity used: DisScope − B-1 = (DisScope − B-tau) − (B-1 − B-tau), i.e. scope effect minus gate effect (it holds exactly, e.g. random: −1.4 − (−19.3) = +17.9).

Definitions checked in code: B-1 = batch scope only with threshold 1/6 on the Beta penalty (U+1)/(U+S+2) − 1/2, i.e. **U ≥ 2S + 1** (`scripts/batchwide_dev.py`, `ONE_INCIDENT`); B-tau = batch scope only with the frozen threshold 0.25, i.e. **U ≥ 3S + 2** (`src/ams/research/dynamic/policies.py`, `threshold = 0.25`). B-1 is therefore *not* an unconditional first-incident rule: one SAFE verdict in the batch already blocks a single UNSAFE one.

## 4. What the existing evidence establishes, and what it does not

**Establishes**

1. The only confirmatory result (Table 1) separates *narrow from wide scopes*, not DisScope from simple batch rules: on both pre-planned placements of the locked-test groups DisScope and B-1 make identical retrieval decisions and receive identical recorded answers. B-tau fails on distributed placement (72.9 points more exposure).
2. Gate and scope effects can be separated with stored runs. The stricter gate (waiting) costs loss in every auditor type (B-1 beats B-tau by 5–24 points). Widening helps relative to the same gate in every auditor type, strongly when audits find the attacks (−32.3, −18.9) and barely under random or detector-guided audits (−1.4, −1.6).
3. DisScope beats B-1 when audits find the attacks (−7.9 with true verdicts, −13.7 with false flags) and when a false flag hits an innocent contributor (+22.4 points of B's useful facts on the 24 locked-test groups, post-hoc).
4. B-1 beats DisScope when audits find few attacks (+17.9 random, +17.5 detector-guided), and over the 134 author-chosen cells (+10.2 [9.0, 11.3]). Under sparse audits DisScope's deficit is the waiting cost of its stricter gate; widening does not compensate for it.

**Does not establish**

- Any of point 2–4 on independent data. The 134 cells are author-chosen development cells on 8 groups; the auditor-dependent split is exploratory. The group bootstrap over 8 groups gives narrow intervals that reflect only between-group variation of these 8 groups.
- Answer-level effects of the gate/scope split: Table 45 covers only the two placements where B-1 and DisScope coincide, by prompt matching, not by execution.
- That contributor-level widening adds anything in the main benchmarks (Context-wide and Contributor-wide coincide on every locked placement).

## 5. Content-filter baseline

Already available (App. L, Table 48; post-hoc, retrieval only; same stores, tickets and budget; eta* = 0.7 fixed on dev): the audit-fed content filter leaves 78.1% of attacks exposed vs DisScope 0% (−78.1 [−87.5, −66.7] in the informative cells), blocks unlinked relays (0 vs 58.3%), and keeps more benign content on distributed placement. No further baseline is needed; cite it next to B-1/B-tau.

## 6. Single most important remaining experiment

An independent, frozen test of the auditor-dependent crossover: **DisScope vs B-1 under informative audits and under sparse uniform audits on fresh groups** (Prompt 2). Without it the crossover stays exploratory.

## 7. Limitations of this audit

- Retrieval-level metrics throughout, except Tables 1 and 45.
- Table 43 (dev batch-only, 17 cells) was not re-checked cell by cell; Tables 1, 2, 44 and 45 were (163 values, all match).
- The 134-cell mean weighs cells equally; it describes the author-chosen grid, not a deployment mix.
