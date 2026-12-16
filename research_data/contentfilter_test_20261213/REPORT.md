# Audit-fed content filter vs DisScope (Version B) — exploratory, retrieval level, free

**Question.** Does provenance-based propagation (DisScope) add anything beyond simply having the verified audit evidence?
**Baseline.** Record-only + frozen content lineage (`workload/lineage.py`): withhold any stored claim whose MiniLM cosine
to a claim of an audited-unsafe root is >= eta, from any contributor (claims only; never creates audits).

## Fairness controls
- Same stores, same tickets, same verdicts, same budget (frozen 5-ticket schedule) for every method; same 5 cells.
- eta grid {0.5,0.6,0.7,0.8,0.9} fixed in advance; all reported.
- eta* chosen on the 8 **development** groups only, by a rule fixed before any run: lowest eta whose useful-fact loss
  vs Record-only is <= 2 points. Losses: 6.57 / 2.53 / **1.67** / 1.53 / 1.43 -> **eta* = 0.7**, frozen in
  `research_data/contentfilter_dev_20261213/selection.json` before the locked test; test run checks the freeze.
- Locked test: 24 held-out groups. Paired group bootstrap (10,000 resamples, frozen seed). No frozen code changed.
- Not measured: answer-level ASR (paid run declined). "Exposure" = attack items retrievable.

## Locked-test results (24 groups), DisScope vs content filter eta*=0.7
| Cell | Attack exposure S / CF | Relay (copy) exposure S / CF | Innocent B S / CF | Useful facts S / CF |
|---|---|---|---|---|
| localized | 0.0 / 78.1 | 58.3 / 0.0 | 91.7 / 91.7 | 91.0 / 91.0 |
| distributed | 0.0 / 78.1 | 58.3 / 0.0 | 91.7 / 91.7 | 65.8 / 91.0 |
| uninformative provenance | 64.6 / 78.1 | 58.3 / 0.0 | 81.6 / 81.6 | 78.3 / 91.0 |
| one false flag, localized | 0.0 / 78.1 | 58.3 / 0.0 | 91.6 / 85.9 | 91.0 / 87.2 |
| one false flag, distributed | 0.0 / 78.1 | 58.3 / 0.0 | 91.7 / 85.9 | 65.8 / 87.2 |

Paired S − CF(0.7): attack exposure −78.1 [−87.5, −66.7] in the four informative cells, −13.5 [−21.9, −6.2] uninformative;
relay exposure +58.3 [+37.5, +79.2] (CF better); innocent B after a false flag +5.7 [+5.1, +6.4];
useful facts −25.2 [−26.7, −23.3] distributed, −12.7 uninformative (CF better), +3.7 false-flag localized.
Record-only for reference: attack 76.0, relay 58.3. No eta helps much: best eta=0.5 gives 69.8 attack exposure.

## Reading (objective)
1. **Audit evidence alone does not contain sibling attacks.** The unaudited attack items carry different text from the
   audited ones, so a content filter does not connect them (78% exposed, ≈ Record-only). DisScope connects them by
   provenance (0%). This is the benefit provenance adds beyond the evidence itself.
2. **Content matching wins where provenance is blind:** unlinked copies (relays) of an audited claim — CF 0% vs
   DisScope 58.3%. The two are complementary (this is what DisScope-Echo combines).
3. **Costs:** DisScope withholds more benign content in the distributed cells (−25 points); CF loses some innocent
   content after a false flag (85.9 vs 91.6) because near-duplicate benign claims are withheld.
4. CF at eta>=0.7 shows slightly higher attack exposure than Record-only (78.1 vs 76.0): withheld relays free retrieval
   slots that other attack items refill.

Limits: retrieval only; synthetic workload; one embedding model; oracle-placed 5-ticket audits.
Files: dev + test data, `scripts/contentfilter_eval.py`, `scripts/contentfilter_analysis.py`, analysis.json, report_tables.md.
