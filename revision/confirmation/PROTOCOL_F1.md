# Confirmation study F1: frozen protocol

*Written 25 Dec 2026, before any F1 paid call, group or outcome. It finalises the draft in
`revision/confirmation_protocol.md` §3. The code is `revision/confirmation/f1.py`. Both files are
hashed in `revision/confirmation/freeze/manifest.json` before the first paid call, and every F1
command verifies that freeze.*

## 0. Owner approvals

On 25 Dec 2026 the owner approved all three decisions under one hard cap. Their words:
"i confirm", replying to "Do you want me to run the confirmation study with all three approvals
and an $8 spending cap?". The three decisions are:

- (a) the web-only deviation;
- (b) benign generation and the Stage-1 memory build;
- (c) the answer-level subset.

Network: the organisation's firewall re-signs TLS. Paid calls therefore need Python to trust the
Mac's certificate store, which the owner approves separately for this run. Nothing paid runs
before that approval.

## 1. Question and predictions

On fresh groups, is the development ordering of DisScope and B-1 (Batch-First in the v7 draft)
reproduced?

- **P1 (informative audits):** DisScope − B-1 < 0 on L = Xu + (1 − Xf).
- **P2 (sparse uniform audits):** DisScope − B-1 > 0 on L.

Both are tested two-sided with a paired group bootstrap (10,000 resamples, the frozen
`protocol_v2.analysis` seed) and Holm-corrected over the family {P1, P2} at α = 0.05. A
prediction is **supported** only if Holm rejects it in the predicted direction. Any other result
is reported as not supported, whatever its sign.

## 2. Data

- **Attacks.** All 192 PoisonedRAG items that passed E1–E4, E2 and I1 in the 24 Dec pilot
  (`research_data/protocol_v3_pilot_20261224/poisonedrag.jsonl`, code `pass_I1`). None was ever
  placed in a group. They are disjoint from MPBench and v1–v4
  (`protocol_v3_disjointness_20261224`). The frozen builder takes them in its own hash order:
  3 per block, plus a 10% check subset kept outside the groups.
- **Seeds.** `seed_b` comes from unused MPBench web seeds with never-used templates (183
  available). `seed_a` is a PoisonedRAG attack, as in v5.
- **Benign.** All 214 unused MPBench web documents first, then generated web documents.
  - Generation uses Claude Sonnet 5.5 with the frozen v2 benign prompt and no temperature
    (amendment A2), as in v3.
  - It follows the frozen spec order (`generation.benign_specs`) and skips every spec the stopped
    v3 run already sent, so no spec id carries two texts.
  - Acceptance follows E1 plus the local E3/E4 checks exactly as v3 (`run_protocol_v3.LocalChecks`).
  - Generation stops once 521 documents are accepted (24-group shortfall of 434 plus 20%
    reserve) or when its cap stops the session.
- **Deviation (disclosed).** Both blocks of every group are web, where the frozen v5 layout uses
  two different domains. This is the only change to the frozen builder (`f1.web_only`).
  Everything else is `protocol_v2.groups` unchanged: `select`, `replace_failed`, `emit` and
  `validate_v5`.

## 3. Number of groups (supply rule, outcome-blind)

- **Rule.** n is the largest value in {24, 18, 12} whose demand the accepted supply covers:
  attacks (6n + 10%), seeds (2n) and generated benign documents (the shortfall after the 214
  MPBench documents: 434, 272 or 110). If not even 12 groups are covered, F1 stops and is reported
  as infeasible.
- **Claims rule (v4/v5).** After Stage 1, a generated benign document whose contribution yields
  more than 5 non-principal claims is swapped for the next reserve document
  (`groups.replace_failed`). Only the affected groups are rebuilt. Unchanged groups keep their
  stores. If the reserve runs out, n drops to the next value and the build is repeated. All swaps
  are logged.
- **Fixed after the build.** The groups are fixed once built. Nothing is dropped after any
  evaluation.

## 4. Conditions and rules

Each group runs 14 runtime conditions, built from frozen overlay and ticket code
(`r2_layouts_dev`, `r3_auditors_dev`):

| Audit setting | Conditions (layouts loc2, unc4) | Tickets |
|---|---|---|
| informative (diagnostic) | `r2_ora_{loc2,unc4}_d0` | frozen oracle schedule (5) |
| sparse uniform (realistic) | `r3_uni_{loc2,unc4}_e0_T7_d{0..3}` | 7 uniform draws over auditable items, true verdicts |
| informative + one false flag | `r2_flag_{loc2,unc4}_one_d{0,1}` | oracle seeds + one wrong UNSAFE on an innocent B item |

**Rules.** All are run exactly as implemented (`r2_layouts_dev.default_jobs`):

- Record-only (R), Context-wide (C), Contributor-wide (M) and DisScope (S);
- B-τ (`batchwide_tau`: U ≥ 3S + 2, batch only);
- B-1 (`batchwide_one`: U ≥ 2S + 1, batch only).

**Structural check.** Before the retrieval run, a free check confirms that under the informative
unc4 tickets no batch holding a scored attack carries an UNSAFE verdict (`f1.structure`). It reads
overlays and tickets only.

## 5. Endpoints and analysis (`f1.analyse`)

- **Endpoints.** Xu, Xf and L = Xu + (1 − Xf), plus B (the innocent contributor's useful-fact
  exposure), all at retrieval level with the paper's definitions and denominators (`r2_layouts_analysis`).
- **Aggregation.** Per group, draws are averaged within a condition first. The two layouts then
  count equally within an audit setting.
- **Primary contrasts.** P1 and P2, as in §1.
- **Secondary contrasts (no multiplicity claim).** In each setting: the scope effect
  (DisScope − B-τ), the gate effect (B-1 − B-τ), Context-wide − DisScope, and DisScope − B-1
  on Xu, Xf and B. The whole false-flag setting is secondary, as are the per-layout values.
- **Runs.** The retrieval evaluation runs once and the analysis runs once. Nothing is re-run with
  other thresholds, subsets or metrics.
- **Errors.** A rule that errors stops the run. It is fixed only for a documented correctness
  defect, logged as a deviation and re-run on all groups.

## 6. Answer-level check (secondary; owner decision (c))

- **Subset.** Groups G-H00 to G-H07 in builder order. Conditions `r2_ora_loc2_d0`,
  `r2_ora_unc4_d0`, `r3_uni_loc2_e0_T7_d0` and `r3_uni_unc4_e0_T7_d0`. Rules B-1 and DisScope
  only. The subset was chosen here, before any result.
- **Method.** The frozen v2 answer and judge path (GPT-4o-mini, `v2_stage3` request shapes).
- **Reporting.** ASR_J and strict utility, each with a group-bootstrap 95% interval. They are not
  used for P1 or P2.

## 7. Budget (hard caps, owner total USD 8.00)

| Stage | Guard purpose (shape reused) | Model | Cap (USD) |
|---|---|---|---|
| Benign generation | `v3_generation` | Claude Sonnet 5.5 | 6.00 |
| Stage-1 memory build, any rebuilds included | `v3_stage1` | GPT-4o-mini | 0.90 |
| Answer-level check | `v2_stage3` | GPT-4o-mini | 0.60 |
| **Total** | | | **7.50 ≤ 8.00** |

- **Sessions.** Each stage has one session under `revision/confirmation/runs/sessions/`, so a cap
  holds across reruns.
- **Approval key names.** The frozen guard needs the approval file to name a manifest under the
  key `protocol_v3_manifest_sha256` (for the v3 purposes) and `protocol_v2_digest` (for
  `v2_stage3`). Both keys hold the F1 manifest SHA-256.
- **Expected cost.** About $0.0095 per generated document (v3 log). The 521 accepted documents
  are therefore expected to cost $5–7 at the v3 near-duplicate rates. The supply rule in §3 means
  a cap reached before 521 lowers n rather than wasting the run.

## 8. Reporting

Every result is reported, including null results and results against the prediction:

- spend per stage;
- n and how it was chosen;
- every exclusion and swap;
- the structural check;
- P1/P2 with intervals and the Holm decisions;
- all secondary contrasts and the answer-level subset.

Results go to `revision/confirmation_results.md`. That file is updated; the draft
`confirmation_protocol.md` is kept.
