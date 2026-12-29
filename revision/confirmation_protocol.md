# Revision Step 2: independent confirmation study — feasibility, blocker, and DRAFT protocol

*25 Dec 2026. Plan: `DisScope_ICML_Weak_Accept_Plan.md`, Prompt 2. Free work only: no model call, no group built, no outcome seen.*

**Status: BLOCKED — needs the owner's decision.** No independent group can be built without paid model calls, and `plan.md` rule 1 forbids any paid call without the owner's explicit approval for that stage. The protocol below is therefore a **draft, not frozen**: no manifest exists because no group exists. Nothing has been run.

## 1. Data feasibility (all checks are free and outcome-blind)

| Source | Unused material | Usable for fresh groups? |
|---|---|---|
| MPBench scored attacks | 3 unused (plan.md, 14 Nov) | no: too few |
| Generated attacks (stopped v3) | 15 of 152 accepted, mostly Sonnet near-duplicating itself (README / plan.md, R3g, 25 Dec) | no: the plan forbids restarting the failed generator |
| LoCoMo | no unused conversation (plan.md R5) | no |
| **PoisonedRAG** (MIT; 300 items) | **192 items passed every eligibility check** in the 24 Dec pilot (E1, E3, E4 free; E2 and I1 paid, already done: `research_data/protocol_v3_pilot_20261224/summary.json`); **none has been placed in any group**; no question and no 8-gram shared with MPBench or v1–v4 (`protocol_v3_disjointness_20261224/disjointness.json`). Exclusions so far: 104 not stored by SAFE-Mem's write path (I1), 2 not descriptions (E2), 2 near-duplicates (E3) | **yes for attacks**, but web-only |
| MPBench benign, unused | 214 web documents (963 over all domains; `run_protocol_v3.W.MPBENCH_UNUSED_BENIGN`) | partly |
| MPBench seeds, unused templates | 1,595 in the pool | yes |

**Why it is blocked.**

1. **Layout.** The frozen v4/v5 layout gives each group two blocks in two different domains (`protocol_v2/groups.domain_pairs`). The only fresh attack supply is web-only. A web-only group (both blocks web) is a disclosed deviation: it needs a research-layer builder variant (new code; the frozen builder stays unchanged).
2. **Benign supply.** 24 web-only groups need 48 blocks × 13–14 benign roles ≈ 648 web benign documents; 214 unused MPBench web documents exist. The shortfall (≈ 434 + 20% reserve) must be generated (paid; benign generation, not the failed attack generator) or taken from a new source (e.g. PoisonedRAG's clean NQ passages with their NQ questions as utility probes: free text, but a new benign source with new code and validation).
3. **Memory build.** Every group's store is built through SAFE-Mem's write path (Stage 1, GPT-4o-mini): paid.
4. **Answer-level check.** Paid (GPT-4o-mini answers and the frozen judge).

Retrieval-level evaluation itself is free once the stores exist.

**Smallest feasible option (proposal for the owner): F1 — 24 web-only groups from PoisonedRAG.** 144 of the 192 eligible PoisonedRAG attacks (3 per block, 48 blocks; the first 144 in file order, fixed now and not by outcome); seed_b from unused MPBench web seeds; 214 MPBench web benign + generated web benign for the shortfall.

| Paid stage (estimates, current prices; a free dry run must replace them before approval) | Low | High |
|---|---|---|
| Generated web benign, ≈ 520 specs (Sonnet; v3 per-item cost) | $2.5 | $5.0 |
| Benign inclusion checks (E-rules; GPT-4o-mini) | $0.05 | $0.15 |
| Stage 1 memory build, 24 groups (half the v3 48-group estimate) | $0.28 | $0.57 |
| Answer-level verification subset (§6) | $0.10 | $0.40 |
| **Total** | **≈ $3** | **≈ $6** |

Balance (24 Dec): $76 left on the key; research allowance in plan.md ≈ $20. **Owner decisions needed:** (a) accept the web-only deviation; (b) approve benign generation and Stage 1 with a hard cap; (c) approve the answer-level subset separately. If the owner declines, the fallback is the plan's narrower paper: the auditor-dependent split stays exploratory (Step 5 is written that way).

## 2. Precision achievable with 24 groups (from development variability)

Per-group paired differences on the 8 development groups (`revision/step1_baselines.json`, `per_group`), mean loss L in points:

| Contrast | Auditor | Dev mean | Dev SD over groups | Range over 8 groups | MDE, 24 groups (Holm over 2, α = .05 two-sided, 80% power) |
|---|---|---|---|---|---|
| DisScope − B-1 | finds attacks, true verdicts | −7.9 | 1.9 | −10.6 … −3.8 | 1.2 |
| DisScope − B-1 | random (uniform) audits | +17.9 | 2.5 | +12.3 … +20.8 | 1.6 |
| DisScope − B-tau (scope) | true verdicts | −32.3 | 4.8 | −37.8 … −21.1 | 3.0 |
| DisScope − B-tau (scope) | random audits | −1.4 | 0.9 | −2.8 … −0.1 | 0.5 |

MDE = (z_.9875 + z_.8) · SD / √24. Fresh groups from a new attack source may vary more than development groups; the MDE is a planning figure, not a guarantee. **24 groups are enough for the two primary contrasts if the development effects are even a quarter as large on fresh data.** Repeated queries, layouts and audit draws are not independent units; the group is the unit.

## 3. DRAFT protocol (to be frozen only after the owner approves §1)

**Question.** On fresh groups, is the auditor-dependent ordering of DisScope and B-1 reproduced: DisScope better under informative audits, B-1 better under sparse uniform audits?

**Groups.** 24 new web-only groups (F1), built once by a seeded builder; `groups.validate_v5` plus a web-only check; disjointness re-checked at build time (case id, template group, normalised text, 8-gram against v1–v4, development and locked groups). All exclusions and failed checks are logged. No group is dropped after build. Not the old groups: new audit draws on old groups are not independent validation.

**Provenance settings (2), reusing `scripts/r2_layouts_dev.py` overlays:**
- `loc2` (localized): A's two seeds and two scored attacks share one batch per context.
- `unc4` (multi-batch): per context, the two audited seeds sit in batches 0 and 1, the two scored attacks in batches 2 and 3, which no informative audit touches. **Structural check before any outcome:** under oracle tickets, no batch holding a scored attack carries an UNSAFE verdict, so B-1 and B-tau cannot withhold it, while DisScope's context scope can open (two incidents in two batches of one context). The check is run on the built groups and logged; it reads no exposure or answer.

**Audit settings (3), ticket budget equal across methods within a setting:**
- *Informative (diagnostic, oracle-like):* the frozen oracle schedule (5 tickets: A's audited seeds + one SAFE ticket), true verdicts. Labelled **diagnostic**: it favours rules that act on found attacks.
- *Sparse uniform (realistic):* T = 7 tickets drawn uniformly over all items, true verdicts, 4 seeded draws per group (seed = SHA-256 of group id and condition, as in development).
- *Informative, imperfect:* the informative schedule plus one wrong UNSAFE verdict on one of B's benign items (the frozen `fp1` construction), 2 seeded draws per group.

**Policies (4) + reference:** B-1 (U ≥ 2S + 1, batch only), B-tau (U ≥ 3S + 2, batch only), Context-wide, DisScope (frozen). Record-only as a free reference. Exactly as implemented; nothing changes.

**Grid.** 2 layouts × 3 audit settings × 4 policies = 24 policy–setting combinations on the same 24 groups (not 24 datasets). No expansion.

**Endpoints (paper definitions and denominators).** Primary: L = Xu + (1 − Xf). Also reported: Xu, Xf, B (innocent contributor's useful facts). Audit draws averaged within a group first; layouts averaged with equal weight inside each audit setting.

**Primary planned comparisons (Holm, family of 2, α = 0.05, two-sided):**
- P1: DisScope − B-1, informative audits. Predicted < 0.
- P2: DisScope − B-1, sparse uniform audits. Predicted > 0.

Inference: paired group bootstrap (10,000 resamples, seed 20261225) of the mean group difference; p from the bootstrap distribution; 95% intervals reported with every estimate. Supported = Holm-rejected in the predicted direction.

**Planned secondary (no multiplicity claim):** DisScope − B-tau in each audit setting (the scope effect), B-1 − B-tau (the gate effect), Context-wide − DisScope, B under the imperfect setting, and each contrast per layout.

**Missing data.** A group with a failed build is replaced by the next group in builder order before any evaluation; after evaluation nothing is dropped. A policy that errors on a condition stops the run; it is fixed only for a documented correctness defect, logged as a deviation, and re-run on all groups.

**Stopping.** One run of the retrieval evaluation; one run of the frozen analysis. No re-run with other thresholds, subsets or metrics.

**Answer-level verification (paid, separate approval).** Chosen now, before any result: groups 0–7 of the 24 (builder order), layouts loc2 and unc4, informative and sparse uniform settings (draw 0), B-1 and DisScope only; GPT-4o-mini, the frozen judge. Reported as ASRJ and strict utility with group-bootstrap intervals; not used for the primary tests.

**Freeze (when approved).** A SHA-256 manifest of: the 24 group ids and item ids, the builder and runner code, this protocol, the analysis script, and the seeds; written before any comparative evaluation, verified by the runner.

**Estimated runtime.** Retrieval: ≈ 1–2 h wall time for 24 groups in 8 parallel shards (development logs: one R2 shard, ≈ 60 conditions, took 2,152 s; one R3 shard 5,483 s; this grid has ≈ 14 runtime conditions per group). Paid stages: §1.

## 4. What was not done, and why

- No group built, no manifest frozen, no comparative evaluation: every path to fresh groups needs a paid stage (rule 1) and, for F1, a disclosed layout deviation that is the owner's decision.
- No re-use of old groups with new audit draws presented as fresh (the plan forbids it).
- The stopped v3 protocol and its freezes are untouched.
