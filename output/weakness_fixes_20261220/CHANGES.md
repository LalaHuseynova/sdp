# Responses to the six reviewer weaknesses (20 Dec 2026)

Proposed changes only. Nothing is committed to or pushed in safe-mem-paper.

- **Base.** The texts start from safe-mem-paper `0a75fa7`; the intro starts from `intro_latest/`.
- **Batch-only evidence.** It comes from the 13 Dec Overleaf draft (sdp `main`, `paper_v10_p0fixes_20261212_overleaf/`).
- **Method.** The frozen method is unchanged: no definition, constant or decision step.
- **Cost.** There were no paid calls. Every new number comes from a free decision-level script or from existing result files.

## Folder layout (same pattern as `intro_latest/`, `method_latest/`)

| Folder | Replaces / adds in the paper |
|---|---|
| `abstract_latest/sections/00_abstract.tex` | replaces `sections/00_abstract.tex` |
| `intro_latest/sections/01_introduction.tex` | the repo's `intro_latest` version, with the contribution bullets edited |
| `results_latest/sections/05_results.tex` | replaces `sections/05_results.tex` |
| `discussion_latest/sections/06_discussion.tex` | replaces `sections/06_discussion.tex` |
| `appendix_latest/sections/h_decision_level.tex` + `figures/decision_level/fig_pareto.pdf` | new appendix H (`\input` after `g_locomo_safemem`) |
| `appendix_latest/sections/i_batchwide.tex` + `figures/batchwide/fig_falseflag.pdf` | new appendix I, ported from the 13 Dec draft |
| `paper_with_fixes.pdf` | full test build: repo HEAD + `method_latest` + all of the above |

Section 3 is the version in `method_latest/` (already pushed); it was not changed here.

## Weakness by weakness

**1. Headline win close to true by construction.**
- **5.1 "Scope of the localized result".** It now says that both batch-only rules make the same decisions there (App. Table `tab:batchwide-test`). The localized result therefore measures what selectivity saves against Context-wide and Contributor-wide, not what widening adds.
- **5.3 "Batch-only rules" (new).**
  - B-τ misses spread incidents: 72.9% exposure, 72.9 points [61.5, 82.3] above DisScope.
  - B-1 matches DisScope's containment in 15 of 17 cells and is more secure under uninformative provenance or misses.
  - One false flag costs B 22.4 [21.1, 23.6] points under B-1.
  - Only the context level reaches poison in batches that no audit touched (decision level: 21.7% vs 100%).
- **Abstract and intro.** Both say a batch-only rule makes the same decisions in the localized case.
- **What remains true.** On the benchmark cells, the evidence that widening wins is against B-τ, not B-1. Against B-1 it exists only at the decision level. The text says so.

**2. Evadable under the paper's own threat model.**
- **5.2.** The unaudited-batch attacker knows which batches were audited, which the default threat model (A1 in §3) excludes. The paper notes that Context-wide and Contributor-wide pay 25.2 points of strict utility for their protection. The "withheld seeds free retrieval slots" explanation is kept as *plausible* (from the 13 Dec draft). The paper now states that the broader rules are safer when attackers can observe audits.
- **Discussion.** It states when each rule fits: hidden versus observable audit placement.

**3. Hand-set heuristic.**
- **5.3 "Thresholds" (new).** Decisions change only at attainable penalties. With no safe roots, k unsafe roots give k/(2(k+2)). Every τ in (1/6, 1/4] is the same two-root gate, and τ = 0.35 needs **five** roots, which explains its 94–97% exposure.
- **App. H "Threshold sweep" (new).**
  - τ ∈ {1/6, 1/4, 3/10, 1/3, 0.35} for Context-wide, Contributor-wide, DisScope and batch-only.
  - The Pareto figure (`fig:pareto`) and the false-flag table (`tab:dl-sweep`).
  - Result: no rule and threshold is best everywhere. DisScope at τ = 1/4 is on the frontier in 28 of 46 error-free cells, and beaten by ≥ 2 points in 13. A lower threshold harms an innocent contributor under false flags.
- **`prop:share`.** The proposed appendix states the gate as an unsafe share of at least 3/4 + 1/(2a).

**4. Unrealistic audit model.**
- **Limitations.** It now says audits are simulated and, by default, correct and revealed before the first query.
- **Weaker settings already reported.** The random-audit, missed and late audit results stay in 5.2 and 5.3. B-1 is more secure under misses (13.5 [8.9, 18.8], development).
- **Decision level.** App. H findings (iii) and (iv) cover uniform audits and false flags, with intervals.

**5. Small, partly post-hoc evidence base.**
- **5.1.** It gives exact 95% upper bounds for the zero-success cells: 3.8% per attack (0 of 96) and 14.2% per group (0 of 24).
- **Limitations.**
  - It names the 102 of 3,241 MPBench attacks (a targeted subset).
  - It describes protocol v2 as a re-evaluation of the same groups, not an independent confirmation.
  - It lists as post-hoc the SAFE-Mem study, both extensions, the batch-only rules and the decision-level analysis.
- **Not fixable for free:** more groups, more LoCoMo conversations, a second attack template. These need paid runs and your permission.

**6. Unmatched comparison with published defences.**
- **5.1.** The paragraph is retitled "Published defences: context, not a matched test". It was shortened, and the 43.8 / 14.6-point gaps are no longer quoted in the text (they remain in Table 2 and Table `tab:v2tests`). It names the matched comparisons: Record-only, Context-wide, Contributor-wide and batch-only.
- **Missing baselines the reviewer asked for.** The batch-only rules are now in the main text (5.3) and App. I. The threshold sweep with Pareto curves is in App. H (decision level).

## Things you should know

1. **Page length.**
   - The unmodified repo was already over the limit: its Discussion runs onto page 9.
   - With the new Section 3 and these changes, the Discussion ends at the top of page 10, about half a column longer than the repo.
   - Added words: Results +232, Section 3 +206, Discussion +99, intro +48, abstract +32.
   - To make room, I condensed the random-audit paragraph. That **dropped one existing finding**: with concentrated attacks, the boundary audit finds A's benign batch safe and Context-wide leaks 16.3%. Restore it if you want it.
   - Further cuts need a decision across all sections, including your co-authors'.
2. **Missing bibliography entries (already in the repo before these changes).** The repo's `intro_latest` cites `sui2026memsurgeon` and `chen2026memsecbench`, which are in `related_work_20261216/related_work_references.bib` but not in `references.bib`. The test build appended the missing entries from the Related Work bib; the merge must do the same.
3. **No main-text batch-only table.** It was left out to save space; the numbers are in the text and in App. I (Tables `tab:batchwide`, `tab:batchwide-test`). The 13 Dec draft had a compact Table 3 if you prefer one.
4. **Decision-level numbers** are about which records stay eligible for retrieval, not attack success. The text labels them that way everywhere.
5. **Optional paid confirmation, needs your OK:** an answer-level run of the "poison in unaudited batches" placement against B-1. It would turn the decision-level widening result into an answer-level one.

## Sources of new numbers

- Threshold sweep:
  - `sdp/research_data/decision_level_novelty_20261217/sweep.py`, giving `sweep_results.json` and `sweep_table.txt`;
  - `sweep_errors.py`, giving `sweep_errors_results.json` and `sweep_errors_table.txt`;
  - `fig_pareto.py`, giving `fig_pareto.pdf/png`.
  - Both sweep scripts re-run `sim.validate()` against the frozen code first (0 mismatches).
- Batch-only numbers: `sdp` main, `research_data/batchwide_test_20261213/` and `batchwide_dev_20261213/` (via the 13 Dec draft's appendix).
- Exact bounds: Clopper–Pearson, 0 of 96 gives 3.8% and 0 of 24 gives 14.2%.
