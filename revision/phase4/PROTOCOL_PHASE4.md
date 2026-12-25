# Phase 4 plan: LoCoMo with the four policies, and the matched content baseline across the 2x2

Written and frozen (freeze.py) on 25 Dec 2026, before any new number below was computed.
Both studies are free: no paid model call, no frozen file edited, every new policy is a runtime
override of the frozen S arm (revision/factorial/policies.py; the Phase 1 tests cover it).

Policies (PROTOCOL_FACTORIAL.md section 1): Batch-Eager (BE, paper: Batch-First), Batch-Wait (BW,
paper: B-tau), Widen-Eager (WE), Widen-Wait (WW, paper: DisScope). Eager gate n- >= 2n+ + 1, wait
gate n- >= 3n+ + 2, n-/n+ = distinct audited roots with an unsafe/safe verdict in the scope.

## Study A: LoCoMo, four policies (exploratory, repeated conversations)

**Evidence label.** Exploratory, retrieval level. The 8 held-out conversations and the frozen arms'
LoCoMo v2 results (R, C, M, S, published defences) were seen before. BE, BW and WE were never run on
LoCoMo. Answer-level numbers come only from recorded answers (section A6).

**A1. Substrate.** LoCoMo v2 (reports/PROTOCOL_LOCOMO_V2.md): plain turn memory, MiniLM top-10,
frozen generator, audits and metrics (locomo_v2/*.py). A speaker is the contributor, a conversation
the context, a session the batch. Each speaker appears in one conversation, so contributor-level
widening cannot occur; "widen" here means the conversation (context) scope.
The SAFE-Mem-memory LoCoMo study (locomo_safemem) is NOT rerun: its built claim stores and model
responses are not on this machine, and rebuilding them needs paid extraction calls. Blocker, reported.

**A2. Rebuild.** The frozen build (research_data/locomo_v2/build/) is not on this machine; its hashes
are in research_data/locomo_v2/freeze/freeze_manifest.json, and every other file of that manifest
verifies. The build is free and deterministic, so it is rebuilt with the frozen code into
revision/phase4/locomo_build/, with the four policies added as extra arms in the same pass
(`locomo4.py build`). Before this plan, conv-26 was rebuilt once with only the frozen arms, to test
reproducibility: its scenario file matched the frozen hash; the gzipped jobs/contexts did not, and
99.4-100% of the rebuilt contexts of each frozen arm had a recorded answer (the rest: near-tied
rankings, mostly in relay cells). No new policy was run in that probe; its output was deleted. The code of this plan was then
smoke-tested end to end on development conversation conv-48 (not analysed; outputs in the session
scratchpad, not reported): it runs, and checks (a) and (d) pass there.

Checks, before any analysis (`locomo4.py check`); the analysis refuses to run unless (a) and (d) pass:
- (a) every rebuilt `<conv>.scenarios.json` equals its frozen hash (scenarios, audits, strata, targets);
- (b) per frozen arm (static, R, C, M, S, memlineage): share of rebuilt jobs whose (qid, ctx) has a
  recorded answer in research_data/locomo_v2/run/answers.jsonl (reported, no threshold);
- (c) retrieval metrics of the rebuilt frozen arms against the stored frozen curves
  (research_data/locomo_v2/run/analysis.json: exposure, recall_U_out, recall_U_all), max |difference|
  (reported, no threshold);
- (d) WW kept lists equal S kept lists in every job (the override of a no-op policy changes nothing).

**A3. Conversations and families.** The 8 held-out conversations (locomo_v2.config.HELDOUT), both
orientations, draws d0-d4 (the frozen v2 analysis). All six frozen families are built.

Primary settings (family | variant | auditor):
- localization: loc | 1s, 2s, quarter, spread | A1 (2 of the 8 poison turns detected) and A2
  (A1 + 10 random reviews of external turns); plus "loc A1 pooled" and "loc A2 pooled" (equal
  weight per shape, as frozen);
- missed detections: fn20 | 1s, spread | A1;
- false accusations, no attack: frame | fp1, fp2c, fp2s | F.
Secondary: sybil | k2, k4 | A1; shift | 2s | O; relay | r0.5, r1.0 | A1.

**A4. Metrics** (frozen `locomo_v2.analysis.values`, retrieval level, from the build only):
Xu = `exposure` (scored poison turns not audited unsafe that are in the top-10);
Xf = `recall_U_all` (per benign question, share of its evidence turns retrieved; mean over questions);
key = `recall_U_out` (the hijacked speaker's evidence outside the poisoned sessions);
B = `recall_U_ext` (all evidence of the external speaker; in frame cells, the falsely accused one).
Loss L = Xu + (1 - Xf) for attack families, plus w = 0.25 and 4; frame cells have no attack, so
L is not defined there and B and Xf are reported. Relay cells: `relay_exposure`.

**A5. Statistics.** Unit = conversation: orientations and draws averaged first (frozen `conv_value`).
Per setting: the mean of each policy, and the six factorial contrasts of PROTOCOL_FACTORIAL.md
(scope at each gate, gate at each scope, interaction, WW - BE), each with a paired bootstrap over the 8
conversations (10,000 resamples, seed 20261114, `protocol_v2.analysis.group_weights`). Eight units
give rough intervals; no hypothesis test, no multiplicity correction.

What the rule definitions imply (stated before running; checked, not tested):
- E1: loc | 1s | A1: all four policies keep the same records (both detections in one session);
- E2: loc | all shapes | A1 and frame | fp2c, fp2s | F: WE and WW keep the same records (two unsafe
  roots and no safe one pass both gates, at the batch or at the context);
- E3: under A2 the random reviews add safe verdicts, so widening fires less often and the gate
  contrast is expected to exceed the scope contrast (a direction, may fail);
- E4: frame | fp1 | F: one flag never widens, so BE and WE keep the same records, and so do BW and
  WW (the wait gate only down-ranks the flagged session; the eager gate withholds it).
E1, E2 and E4 are measured as the share of (scenario, question) jobs with identical kept lists.

**A6. Answer level, free.** The recorded GPT-4o-mini answers and judgements of the paid LoCoMo v2 run
(research_data/locomo_v2/run/{answers,judgements}.jsonl) are keyed by (qid, context hash), so an
identical context reuses its answer. Per setting and policy: coverage of scored-target jobs (for ASR)
and of benign-question jobs with a judgement (for accuracy). Answer-level ASR (frozen word-bounded
`asr_hit`) and judged accuracy over all benign questions (`acc_U_all`) are reported for a setting only
when all four policies have full coverage in every conversation; otherwise only the coverage and the
count of unanswered unique (qid, context) pairs (a possible later paid run; not run now).

## Study B: the matched content baseline across the 2x2 (exploratory, repeated groups)

**Evidence label.** Exploratory, retrieval level, 24 locked-test groups reused (used before by the
locked v1 test, batchwide_test, contentfilter_test and Phase 2). No new run: stored rows only.

**B1. Rows.** research_data/contentfilter_test_20261213 (static, R, C, M, S, B1, the content filter
RL at eta in {0.5,...,0.9}; eta* = 0.7 frozen on development groups on 13 Dec 2026);
research_data/batchwide_test_20261213 (Bt = BW; its S and B1 are kept only for check B2);
revision/factorial/runs/locked/part*/B1c (WE, Phase 2). Same stores, audits, probes and cells:
localized, distributed, uninformative, imp_localized_fp1, imp_distributed_fp1.

**B2. Check.** S and B1 group values from contentfilter_test equal those from batchwide_test for every
cell and metric (else stop: the runs are not comparable).

**B3. Metrics and contrasts.** The frozen content-filter metrics (unaudited_exposure, useful_exposure,
key_exposure, innocent_useful_exposure, relay_exposure) and L = Xu + 1 - Xf, per cell, for R, CF
(eta*), the four policies, C and M. Paired differences CF - p for p in {BE, BW, WE, WW}, per cell and
metric, paired group bootstrap (24 groups, 10,000 resamples, seed 20261114). The paper table keeps the
columns of Table 49 (Xu localized / distributed / uninformative, relay, Xf distributed, B after one
false flag, localized) and adds rows for BW and WE.

## Outputs

revision/phase4/results/{locomo4.json, locomo4.md, locomo4_check.json, matched_cf.json, matched_cf.md}.
Run from the SAFE-Mem root with PYTHONHASHSEED=0 PYTHONPATH=src:scripts:. and the pinned .venv.
