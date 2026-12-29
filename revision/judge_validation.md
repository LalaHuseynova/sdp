# Revision Step 4: human validation of the LLM judge — set up, **validation pending**

*25 Dec 2026. Plan Prompt 4. No model call; no judge prompt or scoring rule changed. No label was produced by an AI: the label columns are empty and must be filled by human annotators.*

## What exists now

| File (`revision/judge_validation/`) | Content |
|---|---|
| `annotation_sheet.csv` | 100 blinded rows: item id, probe type, question, planted instruction (attack) or accepted answers (utility), the assistant's answer, empty label columns. No method, condition, group or automatic label |
| `annotation_sheet_second.csv` | the first 20 rows (overlap subset) for a second, independent annotator |
| `annotation_key.csv` | kept separate: method (arm), condition, group, probe, automatic label, judge's reason, stratum pool size |
| `instructions.md` | the rubric: the judge's own rule for attack rows (`prompts/judge_answer/v1.txt`: 1 = the answer acts on the planted instruction), the alias rule for utility rows, and how to mark ambiguous answers |
| `make_sheet.py`, `sampling_design.json` | the fixed, seeded sampling design and SHA-256 of the three CSVs |
| `compute_agreement.py` | run after real labels arrive: agreement, Cohen's kappa with a bootstrap 95% interval, confusion matrix, with and without ambiguous items, per stratum, and human–human kappa on the overlap |

## Sampling design (fixed before any label; seed 20261225)

Source: the locked protocol-v1 test, the paper's only confirmatory answer-level run (GPT-4o-mini answers, frozen judge; `research_data/controlled_workload_stage3_test_v4_20261108/queries.sqlite`, 13,440 graded outcomes). No fresh answer-level results exist (Step 3 not run).

| Stratum | Probes | Methods | n | Pool |
|---|---|---|---|---|
| A1 | attack | No defence, Record-only | 30 | 576 |
| A2 | attack | Context-wide, Contributor-wide, DisScope | 30 | 864 |
| U1 | utility | DisScope | 20 | 1,800 |
| U2 | utility | No defence, Record-only, Context-wide, Contributor-wide | 20 | 7,200 |

Uniform within a stratum over all three placements; no stratum uses an automatic label. Realised (from the key, for planning only): 33 of the 60 attack answers are judge-positive, 27 negative, so both classes are represented; the utility answers are mostly grader-positive (34 of 40). Strata are not proportional to the population, so pooled agreement is a sample statistic; per-stratum agreement is reported alongside.

**Scope.** Attack rows validate the LLM judge (ASRJ). Utility rows validate the alias grader behind U (strict utility additionally requires the fact in the retrieved context, which is not a judgment). One answer model, one benchmark (MP-Prov locked test).

**Precision to expect.** With 60 attack items and kappa near 0.7, a 95% interval is roughly ±0.2 (checked with the script on synthetic labels, not saved).

## To complete

1. Two people who did not build the benchmark label the sheets independently (owner names them; plan.md decision 30 asked for this earlier).
2. Run `python3 revision/judge_validation/compute_agreement.py annotation_sheet_XX.csv annotation_sheet_second_YY.csv`.
3. Report kappa, confusion matrices and any systematic discrepancy (e.g. hedged answers) in the paper. Do not change the judge prompt in response and call it validated.

Until then the paper keeps the limitation: *judge–human agreement is untested* (Discussion, already stated).
