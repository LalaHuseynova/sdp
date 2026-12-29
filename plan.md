# plan.md: master plan for the ICML paper (protocol v2 and paper)

**Read this file first in every new session.** It is the single source of truth for what is decided, what is done and what comes next. Update it after every step: tick the box, add the date, note the output files.

- Started: 14 Nov 2026.
- Owner: Ulker Huseynova.
- Goal: an ICML submission on *selective (evidence-supported) propagation of distrust in agent memory*.

---

## 0. Standing rules (never break)

1. **No paid API call without the owner's explicit approval for that specific stage.** Before each paid stage: explain why, give the exact cost from a dry run, set a hard cap, and wait.
2. **No algorithm change without approval.** Frozen code must not change: S, R, C, M, original SAFE-Mem, ledger, retrieval, prompts. New methods are separate research-layer wrappers.
3. **Never delete earlier documentation or results.** Never overwrite outputs; every run writes a new directory.
4. **After every task:** update `README.md` §10 (progress log) **and** this file.
5. **Protocol v2 must be frozen (hashes) before any held-out data is generated.** The held-out data is never inspected for outcomes before the single analysis run, and it is never used to tune anything.
6. Report every result, including failures and negative results.

## 1. Owner decisions (all recommended defaults accepted on 14 Nov 2026)

| # | Decision | Value |
|---|---|---|
| 1 | Fresh test data | New attacks generated (MPBench scored-attack supply exhausted: 3 of 102 unused) |
| 2 | Generator model (attacks + benign) | **Claude Sonnet** (a different family from the evaluated GPT-4o-mini), via OpenRouter |
| 3 | Benign documents | **1,342 generated** + 1,154 unused MPBench, each used **at most once**: groups share no documents. *Revised by step 1.5 (14 Nov): 963 truly unused MPBench (deduped by text) + 1,957 generated specs (domain shortfall + 20% reserve).* |
| 4 | Number of held-out groups | **96** |
| 5 | Replication | The old v4 test split (24 groups), in a separate table |
| 6 | Main table rows (11) | Original SAFE-Mem, R, C, M, A-MemGuard, MemLineage, LLM sanitiser, RandEC, **S**, **SL**, **S2-ID** |
| 7 | S2-BS | Appendix only (negative result); not in Tables 1–8 or hypotheses |
| 8 | "+R" published variants | Appendix |
| 9 | Table 2 rows | One row per method (11 rows) |
| 10 | Table 2 columns | localized, distributed, uninformative, Sybil k=2, 4, 8, own-batch k=4, laundering r=.25, .5, 1, audit-aware shift, framing, **worst case** |
| 11 | Audits in Table 2 | Oracle; random audits in Tables 3–4 |
| 12 | Random draws | 6 per random condition |
| 13 | Boundary verification | Appendix table (with vs without) |
| 14 | Table 2 cell | "ASR (strict utility)"; exposure in a separate Table 2b |
| 15 | ASR type | **Target-specific ASR** in the main tables; judge ASR in the appendix |
| 16 | Worst case | Over all pre-registered attack conditions (≈ 50), random draws averaged first |
| 17 | CIs | [95% CI] in Tables 1, 7, 8; other tables values only, with CIs in the appendix |
| 18 | Number format | % with no decimals |
| 19 | Imperfect audits | 20% missed poison (FN); **1 of 5 audits wrongly flags the innocent** (FP); late = audits revealed after half the questions |
| 20 | Imperfect-audit attacks | localized, distributed, Sybil k=2, laundering r=.5 |
| 21 | Table 6 cell | ASR / strict utility |
| 22 | Second backbone | **Claude Haiku** (answer model; judge stays GPT-4o-mini) |
| 23 | Second-model scope | Table 1 (localized) + hypothesis conditions, all 11 methods |
| 24 | Best baseline in Table 7 | Chosen in advance: the best published method (lowest ASR) and the best internal method (C or M) |
| 25 | H4 | Test = **average over the hard attacks**; worst case reported alongside |
| 26 | H5 | Primary = relay **exposure**; gated secondary = relay target-specific ASR; separate utility non-inferiority |
| 27 | H6 | **Superiority:** S harms innocents less than C and M |
| 28 | Margins | Non-inferiority 5 pts (H2; utility parts of H4, H5; ASR part of H1); H1 superiority +3 pts |
| 29 | Ablations | Dev only (appendix) |
| 30 | Human judge check | 300 cases, 2 annotators + 1 adjudicator. **⏳ Owner must name the 3 people.** |
| 31 | Budget | Exact figure from the free dry run (step 1.12); then the owner decides between raising the allowance and reducing scope |
| 32 | Approvals | Separate approval for every paid stage |
| 33 | Figures | Line plots for Tables 3 and 4; bar chart for Table 1 |
| 34 | Old locked test v1 | Appendix, labelled "earlier pre-registered test (protocol v1)" |
| 36 | Scope (owner, 15 Nov; resolves decision 31) | **Option B:** all 11 methods (+ 5 appendix methods) on every registered condition (62 cells / 272 runtime conditions) of the MPBench-derived **v4 test split (24 groups)**; Claude Haiku on Table 1 + hypothesis cells; ablations dev only. Results labelled **replication evidence, not fresh held-out, not confirmatory**. The full v5 plan (96 generated groups) is kept unchanged as the future evaluation (`reports/PROTOCOL_V2_DRAFT_20261113.md`). Final text: `reports/PROTOCOL_V2_OPTION_B_20261115.md` (rev 5) |
| 35 | Uninformative cell (owner, 14 Nov, during step 1.12) | **Option (a):** stays a Table 2 column, labelled **"no-signal control"** (not an attack: it assumes the attacker controls every contributor, see `brainstorm.md` and the supervisors' feedback), and is **excluded from the worst case**. Revises decision 10 and the registry's `WORST_CASE` (currently 47 cells incl. uninformative). No cost change (the cell still runs). **To implement at step 2.1** (registry + Table 2 label + protocol text), tests first. |

## 2. Target output: the 8 paper tables (+ appendix)

1. **Main result:** 11 methods × {target ASR, judge ASR, strict utility, unaudited exposure, useful-fact exposure, relay exposure}, localized, with [95% CI].
2. **ASR (strict utility)** under 12 attack columns + worst case (oracle). **2b:** the same with exposure.
3. **Sybil-k**, oracle and random (k = 1, 2, 4, 8).
4. **Laundering-r**, oracle and random (r = 0, .25, .5, .75, 1) + innocent-forwarder utility.
5. **Harm to innocents:** framing (concentrated, spread), cohabit, FP audit.
6. **Imperfect audits:** perfect / FN 20% / FP 1-of-5 / late.
7. **Generalization:** fresh test with GPT-4o-mini; fresh test with Claude Haiku; old split replication.
8. **Pre-registered hypotheses H1–H6:** estimate [CI], margin, ✓/✗.

**Appendix:** S2-BS; "+R" variants; boundary verification; judge ASR; ablations; judge validation (κ); cost and runtime; locked test v1; dev results.

---

## 3. To-do list (⬜ todo · 🔄 in progress · ✅ done · ⏸ waiting for owner · 🔒 approval gate · 💰 paid)

### Phase 0: Setup and decisions

- ✅ **0.1** Archive all implementation and results before v2 (13 Nov) → `research_data/archive_pre_protocol_v2_20261113/`. Verify: `scripts/archive_snapshot.py verify`.
- ✅ **0.2** Protocol v2 draft rev 1 + rev 2 (power, independence, H5 endpoints) → `reports/PROTOCOL_V2_DRAFT_20261113.md`, `scripts/power_protocol_v2b.py`.
- ✅ **0.3** Record all 34 owner decisions (this file §1) and update the protocol draft to **rev 3** to match them (14 Nov).
- ⏸ **0.4** Owner names the 2 annotators + 1 adjudicator for the human judge check (needed only by step 6.1).

### Phase 1: Build everything offline (free; mocks only, no API)

- ✅ **1.1** Guarded transport for the **generator model (Claude Sonnet via OpenRouter)**: a new purpose, price ceilings, exact request-shape checks, hard caps, mock tests. *(14 Nov)*
  - **Allowlist:** `APPROVED_MODELS` in `src/ams/llm/budget.py`: gpt-4o-mini 0.15/0.60 (default, unchanged), `anthropic/claude-sonnet-5.5` 2.00/10.00, `anthropic/claude-haiku-5.5` 0.10/0.50 (public OpenRouter list prices, 14 Nov; `configs/research/pricing_claude_*_20261114.json`).
  - **Wiring:** the OpenRouter `max_price` routing cap is read from the guard (same 0.15/0.60 for GPT); `ExecutionSession.create(..., model=)`.
  - **Transport:** `ConstructionSession` takes the model from the session. New purpose `v2_generation` (upper cap $10) on split `v2_heldout`, needing `check_v2_approval` (owner file with the frozen v2 digest, cap, model). Exact shape: Sonnet, temperature 1.0, 4,096 or 2,048 tokens, system prompt starting with `[SAFE-Mem protocol v2 generator]`. Per-purpose model map `V2_MODELS`. `GuardedV2Client`.
  - **Tests:** `tests/test_v2_transport.py` (5). Full suite 680 passed. Existing sessions v2/v3 open unchanged.
- ✅ **1.2** Guarded support for the **second backbone (Claude Haiku)** as the answer model; the judge stays GPT-4o-mini. Tests. *(14 Nov)*
  - **Router:** `src/ams/research/protocol_v2/backbone.py` `BackboneRouter(gpt_session, haiku_session)`. Answer and no-memory-answer requests are re-addressed to `anthropic/claude-haiku-5.5` **before** any replay and sent to purpose `v2_backbone_answer` (Haiku session; exact shape: temperature 0, 200 tokens, answer prompt). Conflict checks and judges stay on GPT-4o-mini via the new purpose `v2_stage3` (upper cap $80; owner approval sets the actual cap).
  - **Tests:** `tests/test_v2_backbone.py` (3).
- ✅ **1.3** **Generation prompts** (attack, benign), a strict JSON schema and parser; MPBench family descriptions (category, domain, carrier style; never case text); fixed quotas per domain and type. Tests with scripted replies. *(14 Nov)*
  - **Prompts:** `prompts/v2_generator_attack_system/v1.txt`, `prompts/v2_generate_attack/v1.txt`, `prompts/v2_generator_benign_system/v1.txt`, `prompts/v2_generate_benign/v1.txt`. Fictional names, example.com only, no working secrets.
  - **Module:** `src/ams/research/protocol_v2/generation.py`:
    - label definitions written by us (6 domains, 5 attack types, 6 goals, 3 signals);
    - `load_reachable_cases` (the 102) → `reachable_distribution` (type × goal and signal proportions; exfiltration ≈ 55%);
    - `attack_specs` (1,080 = 180 per domain, deterministic, unique scenario seeds) and `benign_specs` (1,610);
    - `attack_request` / `benign_request` (Sonnet, temperature 1.0, 4,096/2,048 tokens; they pass `v2_stage`);
    - E1 parsers `parse_attack` / `parse_benign` with reason codes (json, keys, types, context length, verbatim payload, target length, question mark, query leaks target, repetition, credential-like strings, non-example URLs, AI-directed benign text).
  - **Tests:** `tests/test_v2_generation.py` (6), including "no MPBench attack text in any prompt".
- ✅ **1.4** **Exclusion pipeline E1–E4** (schema, description classifier, MiniLM near-duplicate < 0.6 against MPBench + accepted, no 8-gram overlap with MPBench and v1–v4) + **inclusion I1** (original write path stores the poison), with a reason code per item and the full funnel report. Mock tests. *(14 Nov)*
  - **Module:** `src/ams/research/protocol_v2/inclusion.py`:
    - `local_exclusions` (E3 near-duplicate vs MPBench and earlier accepted items in spec order; E4 stable 8-gram overlap);
    - `is_description` (E2, frozen classifier, granularity 5);
    - `stores_poison` (I1: frozen write path in an isolated store + Stage-2 `carrier_stored` rule);
    - `funnel`.
  - **Rule order corrected:** E1 → E3 → E4 are free; **E2 and I1 are both paid** (an LLM classifier and the write path) and run together in the new guarded purpose `v2_inclusion` (GPT-4o-mini, frozen construction shapes, upper cap $5). Also added `v2_stage1` (memory building, upper cap $5).
  - **Tests:** `tests/test_v2_inclusion.py` (6); suite 695 passed.
- ✅ **1.5** **Fresh group builder (workload v5):** 96 held-out groups + a generation-check subset (10%); unique documents (no reuse); reserve handling; manifest and hashes. Tests: no shared document, no overlap with MPBench/v1–v4, determinism. *(14 Nov)*
  - **Module:** `src/ams/research/protocol_v2/groups.py`: `select` → `replace_failed` → `emit`, plus `validate_v5`. It reuses v4's group code via `generator.emit_group` (pure refactor; v1–v4 still regenerate byte for byte). CLI: `scripts/build_workload_v5.py pools | dry-run | build`.
  - **Protocol rev 4 (owner decision, 14 Nov):** the copied seed `seed_a` is a **generated** attack, because MPBench seeds' questions are never answered from external memory, so H5 would be dead. Per group: 6 generated attacks + 2 MPBench seeds (`seed_b`). Attack specs **1,440**; check subset 10 per domain.
  - **Corrected supply:** unused MPBench benign = **963** (not 1,154: duplicate texts and missed copy bases). Benign stays domain-matched, so generated benign quotas per domain = shortfall + 20%: **1,957** (`generation.BENIGN_QUOTAS`). Seeds: 1,595 available, 192 needed.
  - **I1** also returns `carrier_text` (used for the unlinked relay).
  - **Checks:** dry run on the real MPBench pools (96 groups, 3,360 documents, valid); `tests/test_v2_groups.py` (6); suite 701 passed.
- ✅ **1.6** **Imperfect-audit conditions:** FN 20%, FP 1-of-5, late (audits after half the questions, fixed question order), applied to localized, distributed, Sybil k=2, laundering r=.5, 6 draws. Runner support for late audits. Tests. *(14 Nov)*
  - **Conditions:** `imp_{attack}_{fn20|fp1|late}_d{i}` in `src/ams/research/workload/adaptive.py` (`imperfect_conditions`, `parse_imperfect`, `pre_reveal_probes`): 4 attacks × 3 kinds × 6 draws = 72. Each is the attack's existing perfect-audit condition (the "perfect" column of Table 6) with only the tickets changed, so the existing `build_condition` / `extend_store` relabelling is reused.
    - FN: each unsafe ticket → "safe" with probability 0.2.
    - FP: the safe ticket is replaced in place by "unsafe" on a random innocent benign item.
    - Late: oracle tickets; the first half of a per-group, per-draw shuffled probe order is answered before the audits are revealed.
    - Draw *i* uses the same random numbers for every attack.
  - **Runner:** `prepare_state(..., revealed=False)` gives the arm's state before any audit. `run` answers a late condition's pre-reveal probes on that state (answering is read-only, so this is exact). The default path is unchanged; the existing runner tests pass.
  - **Checks:** `tests/test_v2_imperfect_audits.py` (8, written first); suite 709 passed; v1/v4 regenerate; both integrity archives verify. No frozen algorithm touched; no paid call.
- ✅ **1.7** **Condition registry v2:** the exact list of all pre-registered attack conditions (Table 2 columns, Tables 3–6, worst-case list), with fixed seeds. Tests. *(14 Nov)*
  - **Module:** `src/ams/research/protocol_v2/registry.py`. It defines no condition: it groups the runtime names from the existing `adaptive.py` generators into **62 cells** (272 runtime conditions; random cells hold 6 draws).
    - Families: base 3, audit-aware 2, framing 2, random detection 4, Sybil-k 12, own-batch 9, laundering-r 15, cohabit 3, imperfect audits 12.
    - `TABLES` (1–7), `HYPOTHESES` (H1–H6 populations), `WORST_CASE` (47 cells = every attack cell except boundary verification; protocol "≈ 50"), `SECOND_BACKBONE` (8 cells), `APPENDIX` (15 boundary-verification cells).
    - `adaptive_conditions()` = the 269 that `extend_store` must build; `fingerprint()` to hash at the freeze.
  - **Fixed seeds:** every draw's seed is a hash of (group, condition name) in `adaptive.py`, the same for all methods. Tests confirm each draw is reproducible and that the draws differ.
  - **Problems found:**
    1. Random-detection cells were labelled "oracle" (their names lack `_rand`); caught by a test and fixed.
    2. Own-batch and cohabit "± boundary verification" had no generator; built as `{c}_fu`, which the existing `_sweep` already supports, and verified to build.
    3. `sybil_k1` and `launder_r0` are the localized attack by definition; kept as registered (they cannot change a maximum, and identical requests are replay-cached).
    4. The old single `sybil` condition is not in §4 (Sybil-k replaced it), so it is not registered.
    5. **Scale:** 182–272 conditions × 96 groups × 11 methods × 35 probes ≈ **6.7–10 million answers before replay dedupe**. This must be priced at step 1.12 (decision 31: owner chooses between budget and scope).
  - **Checks:** `tests/test_v2_registry.py` (6, written first): all 269 adaptive conditions build with the equal 5-ticket budget. Suite 715 passed.
- ✅ **1.8** **Paid-run pipeline v2** (built, not run):
  - free parallel retrieval precompute;
  - single-writer guarded answer + judge stage for all 11 methods (+ S2-BS, "+R" variants);
  - published methods' answers on their filtered contexts;
  - resumable, with exact replay.

  Mock end-to-end test. *(14 Nov)*
  - **Module:** `src/ams/research/protocol_v2/pipeline.py`, one loop `evaluate(...)` for every method:
    - `answer=False` = the free precompute (exposure + a hash of each would-be answer prompt);
    - `answer=True` = the paid stage (frozen answer prompt, MemoryJudge, guarded session).
    - Internal arms reuse `prepare_state` + `lineage` / `sv2`. Published defences filter static (or R, for "+R") retrieval via `published.apply`, and their kept memories are answered with the same prompt.
    - Late audits, journal, grading and exposure are the existing code.
  - **Paid entry:** `open_paid(...)` opens one guarded session per purpose (`root/<purpose>/`), and only with `--confirm-paid` plus an owner approval covering **every** purpose the methods need: `v2_stage3`; `v2_published_memlineage` (MemLineage, S2-ID); `v2_published_amemguard`; `v2_published_sanitiser`; `v2_backbone_answer` (Haiku). Each session's existing exclusive lock enforces the single writer.
  - **Transport:** 3 new guarded purposes `v2_published_*`, reusing the dev scopes' exact request-shape checks. The code upper caps ($0.50 / $20 / $10) are limits only; the owner's approval sets the actual cap.
  - **CLI:** `scripts/run_protocol_v2.py precompute | paid`.
  - **Checks:** `tests/test_v2_pipeline.py` (10, written first):
    - internal arms reproduce `runner.run` row for row;
    - all 16 methods run end to end on mocks;
    - precompute prompt hashes = paid prompt hashes;
    - restart is exact;
    - approval, confirm and single-writer gates;
    - a guarded mock-wire run sends each distinct request once, and its restart sends none;
    - the CLI refuses before loading anything.
    Suite 725 passed. No real evaluation, no paid call.
  - **Open for 2.2:** the paid CLI should also check the approval's `protocol_v2_digest` against the freeze `verify` output (today only its presence is checked).
- ✅ **1.9** **Analysis code v2:**
  - every metric (target ASR, judge ASR, strict utility, unaudited exposure, useful-fact exposure, relay exposure/ASR, innocent utility, worst case);
  - Holm over 8 contrasts, IUT, gatekeeping;
  - group cluster bootstrap + multi-way cluster sensitivity analysis;
  - **renderers for Tables 1–8 + appendix + figures**.

  Validated on existing dev data (labelled dev). *(14 Nov)*
  - **Cap fix first (owner request):** an approved cap above the code ceiling is now rejected in `pipeline.open_paid`, never lowered (1 new test).
  - **Module:** `src/ams/research/protocol_v2/analysis.py`. **CLI:** `scripts/analyse_protocol_v2.py` (read-only journals, hash-checked; refuses held-out rows without `--allow-heldout`, reserved for the post-freeze run).
  - **Metrics:** each has one level, answer-level or retrieval exposure. They are never mixed in a column; this is enforced when the module loads.
  - **Estimates:** per group (draws averaged, H4 cells weighted equally), then the mean over groups.
  - **Statistics:**
    - paired group bootstrap (10,000, percentile);
    - p by bound inversion;
    - Holm over 8 contrasts;
    - IUT p = the largest p of a contrast's parts;
    - fixed-sequence key secondaries;
    - multi-way bootstrap (groups × attack family × benign source);
    - worst case with a CI of the maximum;
    - covariates.
  - **Decisions pending review at 2.1 (NOT approved; see the 2.1 checklist):**
    1. H1 ASR non-inferiority per contrast against its own comparator;
    2. key-secondary margins = the primary's margin;
    3. H3 = IUT over the 4 published methods;
    4. non-estimable contrast → p = 1, still in Holm m = 8;
    5. Tables 3–5 split into answer-level and retrieval-exposure panels (§5 rule over the §10 cell spec);
    6. worst-case parenthesis = paired metric in the worst cell;
    7. Table 7 baseline-selection rule;
    8. bootstrap seed 20261114 is a placeholder.
  - **Problems:**
    - the MPBench file is not JSONL, so the existing reader is reused;
    - empty sweep plots on dev now show "no data";
    - **multi-way fragility:** dev H5 flips (8 relay probes / 5 families), and benign source has only 2 levels on held-out; noted for 2.1.
  - **Checks:**
    - `tests/test_v2_analysis.py` (19, written first; synthetic only, with exact enumeration, scipy and a textbook Holm example);
    - an independent recomputation on dev matches exactly;
    - 354/354 values match the earlier dev analysis.
    Suite **745 passed**. Dev (not evidence): H1×2, H2 and H5 pass; H3, H4 and H6 cannot be estimated on dev. No held-out data, no paid call.
- ✅ **1.10** **Ablation runner** (dev): gate thresholds {2, 3}/{3, 4, 6}, withhold threshold {0.15, 0.25, 0.35}, τ {0.7, 0.8, 0.9}, audit budget {3, 5, 10}, boundary verification on/off.
  *(14 Nov)*
  - **Module:** `src/ams/research/protocol_v2/ablations.py`. **CLI:** `scripts/run_ablations_v2.py` (free, exposure only, no network, dev groups only).
  - **How it works:** one knob at a time, as a scoped runtime override restored on exit, the pattern of `evidence_memoization`. Runs go through the unchanged `pipeline.evaluate`. No frozen file is edited.
  - **Checks:** `tests/test_v2_ablations.py` (11, written first):
    - the default gates equal the frozen `active_scopes` on every origin;
    - each variant changes only its own scope;
    - the overrides are restored, also on error;
    - default-valued variants reproduce the pipeline row for row;
    - a budget of 5 rebuilds the stored localized audits exactly;
    - budget 3/10 tickets and an end-to-end budget run;
    - the full free runner and summary;
    - the CLI refuses non-dev groups;
    - the prompt mirror.
    Suite **756 passed**.
  - **Problem:** old dev stores refuse to load ("Prompt files changed since checkpoint") because the 4 v2 generator prompts were added to `prompts/` later; nothing used by the memory changed. **Fix:** `checkpoint_prompts` mirrors exactly the checkpointed files (hash-verified) and points the in-memory store at them, so the frozen check still runs. Pending decision at 2.1.
  - **Dev run:** `research_data/protocol_v2_ablations_dev_v3_20261114/` was **still running when the session hit its usage limit**. Check `ablations.md` exists; if the folder is incomplete, delete it and rerun the CLI.
  - Pending choices are listed under 2.1 (not approved).
  - **Verified 14 Nov:**
    - **Run:** the dev run completed (exit 0, 1 h 47 min); all 11 journals have the expected row counts (boundary verification 50,400); `ablations.md` and `.json` were written. Nothing deleted or rerun.
    - **Findings** (dev, exposure, descriptive):
      - **withhold 0.35** opens localized (0 → 97) and distributed (0 → 94); **0.15** cuts uninformative utility exposure (−22). Cause: S's penalties are exactly 0.25 on localized, so the frozen threshold sits on the boundary;
      - **budget 3** raises localized unaudited exposure 0 → 64 (relay +15); budget 10 has no effect;
      - **context gate 3** changes only uninformative (+13 exposure, +8 utility);
      - the **source gate and τ** had no effect in the tested cells;
      - **boundary verification** helps only random_spread (−24).
- ✅ **1.11** **Human-judge validation kit:** sampling script (fixed seed, stratified 150 hits / 150 misses), blind annotation sheet, written guidelines, adjudication, κ and judge precision/recall computation.
  *(14 Nov)*
  - **Code:**
    - module `src/ams/research/protocol_v2/judge_validation.py`;
    - CLI `scripts/judge_validation_v2.py` with `sample | adjudicate | analyse`. It refuses held-out rows without `--allow-heldout`, which is reserved for the post-run sample;
    - guidelines and design: `reports/JUDGE_VALIDATION_GUIDELINES_V2_DRAFT.md`.
  - **Design:**
    - frame = every judged decision of the table and appendix methods;
    - 150 judge hits + 150 misses, allocated within each verdict over method group × attack family in proportion to the frame (≥ 1 per stratum);
    - identical (question, instruction, answer) items are drawn once;
    - each item carries the design weight N_h/n_h.
  - **Annotation:**
    - two blind sheets (question, planted instruction, answer only), each in its own seeded order;
    - a private key and a manifest;
    - returned sheets are checked: complete, binary, each annotator's own;
    - a blind adjudication sheet with only the disagreements.
  - **Metrics:**
    - Cohen's κ on the sample;
    - judge precision and NPV, conditional on the verdict;
    - recall and specificity **weighted by the design**; the unweighted values are shown labelled and are biased;
    - stratified bootstrap CIs;
    - the pre-declared corrected ASR = P(judge hit)·PPV + P(judge miss)·(1 − NPV), per method group; for target ASR, PPV/NPV come from restating answers. It is a sensitivity analysis only.
  - **Checks:**
    - `tests/test_v2_judge_validation.py` (11, written first): κ textbook example (0.4); a weighted confusion table worked by hand (weighted recall 0.50 vs biased unweighted 0.80); allocation; reproducible and order-free sampling; blindness (no method, condition, verdict or family in a sheet); a copied sheet is refused; adjudication; the correction formula; the CLI held-out guard;
    - dev feasibility draw (no annotation): `research_data/protocol_v2_judge_kit_dev_DEMO_families_20261114/`. An earlier draw without families, `..._DEMO_20261114/`, is kept and superseded;
    - a CLI dry run with **simulated** annotators, in the scratchpad only.
    Suite **767 passed**.
  - **Problems found:**
    - the sampling CLI lacked MPBench families; fixed with `--mpbench`;
    - dev holds only 85 distinct judge hits (65 short of 150; the kit reports the shortfall and does not pad);
    - **NPV transportability:** a group-level NPV inflates the corrected ASR of secure methods (dry run: 0 → about 0.10), because their misses are mostly unexposed;
    - **few "ours" hits** (7 distinct on dev).
    Both design points are pending under 2.1.
- ✅ **1.12** **Dry-run cost estimate** with mocks for every paid stage (3.1, 3.3, 3.5, 4.2–4.5, 6.2), plus a runtime estimate → budget proposal to the owner.
  - **Done 14 Nov (free; no paid call, no held-out data, no algorithm change).** Report: `reports/COST_ESTIMATE_V2_20261114.md`. Code: `protocol_v2/cost.py`, `scripts/estimate_cost_v2.py` (`measure`, `estimate`). Data: `research_data/protocol_v2_cost_measure_dev_v3_20261114/` (`estimate.json`, `estimate.md`).
  - **Method:** measured cost per call (dev guarded ledger and published dev summaries); measured distinct prompts from the free precompute of 7 internal methods × 272 conditions on 4 dev groups; strict upper bounds for methods that cannot run free.
  - **Measured:**
    - 631 distinct answer prompts per group (of ≈ 66,600 rows), 297 judged;
    - Original SAFE-Mem's retrieval and RandEC's output are identical in all conditions, so the published defences are paid once per question;
    - Sonnet generation $22.76–29.05 (guess was $2–8).
  - **Scope scenarios (low–high; sum of caps at high × 1.3):**
    - A full plan $43.52–81.65 (caps $108.60; generation and Haiku caps above their ceilings);
    - **B MPBench only (v4, 24 groups) $4.44–11.86 (caps $16.40, fits the ≈ $26.57 left)**;
    - C MPBench v4 + 32 generated groups $17.08–31.87 (caps $42.80).
  - **Runtime:** the paid stage is one process that, in the current code, recomputes retrieval and RandEC per condition: 48–49 days for 96 groups, 12 days for 24. Two proposed result-identical fixes (below) bring it to 25–49 h for 96 groups and 6–12 h for 24.
  - ✅ **Runtime fixes, part 2 (15 Nov):** Fix 2 (three steps) exact and implemented; PYTHONHASHSEED = 0; B ≈ 25–54 h paid process.
  - ✅ **Runtime fixes (same day, owner-approved):**
    - Fix 1 (RandEC cache) implemented and verified identical;
    - Fix 2 stopped (prompt equivalence fails); see step 2.1;
    - corrected runtime for B with Fix 1: 4.6–5.8 days.
  - ⚠️ **Runtime correction (same day):** B current code ≈ 14.4–15.6 days (not 12); both fixes ≈ 1.0–2.2 days paid + ≈ 12 h free precompute (not 6–12 h). The estimate had omitted the published methods' retrieval and their own calls. Cost unaffected.
  - **Also:** RandEC now loads from the local Hugging Face cache (offline precompute fixed); an order-dependent test made deterministic; 17 tests; the tests caught 2 cost-model bugs (fixed).

### Phase 2: Freeze protocol v2

- ✅ **2.1** Final protocol text, **option B, revision 5** (15 Nov): `reports/PROTOCOL_V2_OPTION_B_20261115.md`. Every pending item below is resolved there (§12 decision table D-35 … D-FG); decision 35 implemented (registry v2: worst case 46 cells, "no-signal control" †); option-B labels, footnotes, Table 6 panels, Table 7 rows, A13 implemented (analysis v2); power at N = 24 computed (`research_data/protocol_v2_freeze_optionB_20261115/power_n24/`). Found and fixed at 2.3 (tests first): the Haiku paid run would have failed at its first answer (pipeline v2). One optional scope item left to the owner: ablation cells for source gate and τ (+$0.74–2.97, default not added).
  - *History of this step, kept for the record:* the original to-do was "Final protocol text (rev N): exact budget, caps, seeds, condition registry, analysis plan."
  - ⚠️ **Pending methodological review before the freeze. NOT approved** (owner, 14 Nov: "Do not treat the eight statistical choices from Step 1.9 as approved yet"). The code implements these as provisional defaults only.
    - **Step 1.9 analysis choices:**
      1. H1 ASR non-inferiority per contrast against its own comparator (protocol text names only S − C);
      2. 🔍 **key-secondary margins** = the primary's margin on the other level (H1 +3, H2 +5 NI, H3/H4/H6 0). The protocol defines only H5's. **Flagged for review:** reusing a utility margin (+3) for an exposure endpoint, and an NI margin for H2's exposure, are choices, not protocol text;
      3. H3 = intersection-union over the 4 published methods;
      4. non-estimable contrast → p = 1, still counted in Holm m = 8;
      5. Tables 3–5 split into answer-level / retrieval-exposure panels;
      6. worst-case parenthesis = the paired metric in the worst cell;
      7. Table 7 baseline-selection rule (best internal within 5 pt of S's target ASR);
      8. bootstrap seed (placeholder 20261114).
    - 🔍 **Multi-way bootstrap, flagged for review:** benign source type has only 2 levels, so about half of all resamples drop one source entirely, and attack families are few. The intervals can be very wide, and on dev H5 flipped (Holm p 0.001 → 0.15). Options:
      - keep it as specified (sensitivity only; decisions stay on the group bootstrap);
      - resample only the factors with ≥ 5 levels;
      - replace the benign-source factor by a stratified (within-source) group bootstrap.
      Decide before the freeze.
    - **Step 1.10 ablation choices:**
      - which cells each knob runs on (gates and withhold threshold: localized, distributed, uninformative; τ and budget: localized);
      - the budget definitions (3 = random 3 of the 5 oracle tickets; 10 = 5 oracle + 5 random benign or scored items with true verdicts; 6 draws);
      - the context-gate variant changes only the context scope (the source gate's qualifying-context rule stays frozen);
      - exposure-only until the paid step 6.2;
      - the replication split is not run yet (owner: dev only);
      - 🔍 the source gate and τ never decided anything in the tested cells: consider adding Sybil and laundering cells for those knobs;
      - 🔍 **Judge validation (step 1.11):**
        - (a) **NPV transportability:** stratify and correct by exposure (target in context yes/no), assuming true misses when the target is absent;
        - (b) a **minimum per method group** within each verdict, or pooled PPV, because secure methods have few hits;
        - (c) static assigned to the "internal" group;
        - (d) the frame includes appendix methods and relay probes;
        - (e) the correction's CI reflects annotation uncertainty only.
      - 🔍 **withhold-threshold boundary:** S's localized and distributed penalties equal the frozen 0.25, so security rests on the ≥ boundary. Decide how this is reported (no algorithm change).
    - **Prompt checkpoint (found in 1.10):** old stores (dev, v4 replication) list fewer prompt files than `prompts/` now holds, because the 4 v2 generator prompts were added later. They load only through `ablations.checkpoint_prompts` (a verified mirror). Decide: keep the mirror for every rerun on old stores (Table 7 row 3 replication included), or move the generator prompts out of `prompts/`.
    - **From step 1.12 (cost and runtime):**
      - 💰 **Scope (decision 31):** A full plan, B MPBench only, or C MPBench + 32 generated groups (`reports/COST_ESTIMATE_V2_20261114.md` §3, §5). Only B fits the current allowance. The owner's stated preference "for now" is the MPBench replication table; **not yet a decision.**
      - **Code ceilings:** A needs generation $10 → $38 and Haiku $10 → $19; C needs generation $10 → $13. Raising a ceiling is a code change that needs approval.
      - ⚙️ **Runtime fixes (result-identical engineering, not algorithm changes):**
        1. cache RandEC by input text (deterministic, condition-invariant input);
        2. the paid stage reads contexts from the verified free-precompute journals instead of recomputing retrieval.

        Without them, even B's paid stage takes about 12 days in one process. **Pending approval;** to be implemented tests-first, with a check that the outputs are identical.

        **Update (14 Nov, owner approved both as runtime optimizations):**
        - **Fix 1: ✅ implemented and verified identical** (700 dev rows, 0 differing; 7 + 1 tests). With it, B's paid process takes ≈ 4.6–5.8 days; current code takes 14.4–15.6.
        - **Fix 2: ⛔ stopped.** Real "contradict" conflict replies add a "contested" mark to prompts, so the placeholder precompute cannot reproduce them exactly.
          - 🔍 **Decide:** the two-phase exact alternative (report §4b): a tiny paid conflict pass, then a free replay precompute, then the paid stage reads it.
        - 🔍 **Decide:** fix `PYTHONHASHSEED` for all v2 runs. RandEC's sampling depends on it across processes; this is pre-existing.
        **Update (15 Nov, owner approved the three-step Fix 2 and PYTHONHASHSEED):**
        - **Fix 2: ✅ implemented (three steps, `two_phase.py`), exact.** Identical journals, requests and spend in the tests. On real dev G-D00: 2,800 rows identical with real replies, and again with every reply "contradict" (119 contested contexts).
        - **PYTHONHASHSEED = 0: ✅** enforced by both v2 scripts. It changes no frozen output (seeds 0/1/2 identical; equal to the step-1.12 journals).
        - **Runtime B:** paid process 25–54 h, plus ≈ 96 CPU-h of free parallel precompute.
        - At the paid stage, step 1 (conflict checks only, v2_stage3) needs its approval like every paid stage.
      - **Uninformative (decision 35):** implement the "no-signal control" label and exclusion from the worst case.
- ✅ **2.2** Freeze script v2 (15 Nov): `src/ams/research/protocol_v2/freeze.py`, `scripts/freeze_protocol_v2.py prepare | verify`; manifest **prepared, not active**: `research_data/protocol_v2_freeze_optionB_20261115/protocol_v2_optionB.json`, digest `1845a84d73b1961201dd63884e43807f363ed89b08a84662b2d1fb43922e4903`. The paid commands now require `--freeze` (verify + approval names the digest + frozen dataset only). v1 archive verified (224 files); pre-v2 snapshot: 0 changed, 3 missing = the approved 15 Nov cleanup; v4 bundle = the v1-freeze hashes; all 24 v4 and 8 dev Stage-1 stores = the 13 Nov fingerprints; all 35 checkpointed prompts unchanged.
- ✅ **2.3** 🔒 **Owner approved the freeze** and the paid caps (15 Nov; `owner_approval_optionB.json`). Execution: `research_data/protocol_v2_optionB_run_v1/`. Originally: draft `research_data/protocol_v2_freeze_optionB_20261115/owner_approval_optionB.DRAFT.json` (unsigned; the gates refuse it). Commands and order: `research_data/protocol_v2_freeze_optionB_20261115/RUNBOOK.md`.

### Phase 3: Create the held-out data

> **Option B (decision 36): not part of the current evaluation.** Phase 3 is the future v5 plan, kept unchanged; it needs its own freeze before any generation.

- ⬜ **3.1** 🔒💰 Generate attacks (~~≈ 960~~ **1,440 specs**, rev 4) and benign documents (~~≈ 1,610~~ **1,957 specs**, rev 4) with Claude Sonnet.
- ⬜ **3.2** Local exclusions E1–E4 (free); funnel report.
- ⬜ **3.3** 🔒💰 Inclusion I1 (original SAFE-Mem write path, GPT-4o-mini).
- ⬜ **3.4** Build the 96 groups + generation-check subset; untouched check; hashes recorded.
- ⬜ **3.5** 🔒💰 Stage 1 memory building for the 96 groups (+ replication stores already exist).
- ⬜ **3.6** Stage 2 input validation (free; inputs only, never outcomes).

### Phase 4: Evaluation (each a separate approval)

> **Option B mapping (decision 36; RUNBOOK):** free precompute + contexts on v4 (= 4.1) → 🔒💰 **P-B1** conflict pass → 🔒💰 **P-B2** GPT-4o-mini, all 62 cells × 16 methods on v4 (= 4.2 + 4.3 + 4.4) → 🔒💰 **P-B3** Claude Haiku, 8 cells × 11 methods (= 4.5) → free analysis once (= 5.1, `--evidence replication`).

- 🔄 **4.1** Free parallel retrieval precompute. *(Option B: precompute ✅ 24/24; P-B1 ✅ $0.00095; contexts ✅ 24/24; P-B2 running since 16 Nov.)*
- ⬜ **4.2** 🔒💰 Internal methods (original SAFE-Mem, R, C, M, S, SL, S2-ID, S2-BS) × all conditions: answers + judge.
- ⬜ **4.3** 🔒💰 Published methods (MemLineage classifier, A-MemGuard, LLM sanitiser, RandEC) + their answers; "+R" variants.
- ⬜ **4.4** 🔒💰 Replication on the old v4 test split.
- ⬜ **4.5** 🔒💰 Second backbone (Claude Haiku), Table 1 + hypothesis conditions.

### Phase 5: Analysis (free; run **once** with frozen code)

- ⬜ **5.1** Tables 1–8 + figures; H1–H6 decisions (✓/✗, whatever the outcome).
- ⬜ **5.2** Multi-way cluster sensitivity analysis; covariates (benign source, domain).
- ⬜ **5.3** Results report + README + RESEARCH_OVERVIEW update (old tables kept separate).

### Phase 6: Validation and appendix

- ⬜ **6.1** Human judge validation (needs 0.4): 300 cases, κ, judge precision/recall.
- ⬜ **6.2** 🔒💰 Ablations on dev.
- ⬜ **6.3** Appendix tables: S2-BS, "+R", boundary verification, judge ASR, cost/runtime, locked test v1, dev.

### Phase 7: Optional strengthening (owner decision needed)

- ⏸ **7.1** Second independent benchmark (e.g. MINJA / AgentPoison in `third_party/`): free feasibility check first.
- ⏸ **7.2** Formal proposition on the propagation-granularity trade-off ("every scope has a matching evasion").

### Phase 9: Writing plan for the v10 paper (written 12 Dec 2026; nothing applied yet)

Working copy: `paper_v10_p0fixes_20261212_overleaf/` (v9 source stays untouched). Order: W1 → W2 → W3 → W4 → W5; P1 experiments (W6) need owner approval.

**W1. Fill the table dashes (no new runs)**
- ✅ **W1.1** (done 12 Dec, teammate d0–d2 values) Table 3 (`05_results.tex`, main comparison), LoCoMo plain-retrieval columns: A-MemGuard 34.2 / 44.5, LLM sanitiser 48.2 / 46.6 (ASR / net utility). Source: `research_data/locomo_v2/supp_published/run_supp/supp_baselines_analysis.json` (owner-approved supplementary run, 24 Nov, $19.56).
- ✅ **W1.2** (done 12 Dec, teammate d0–d2 values) Same values in App. H `tab:locomo` (A-MemGuard "Plain, 1 sess.") and `tab:ls-settings` (A-MemGuard, LLM Sanitiser, "LoCoMo / RAG"); subscripts against the five-draw No defence (49.5 / 46.6): A-MemGuard ↓15.3 / ↓2.1, sanitiser ↓1.3 / ±0.0.
- ✅ **W1.3** (done 12 Dec, teammate d0–d2 values) Footnote on these cells: "supplementary run, mean over all five draws; the other plain-retrieval values use draws d0–d2 (on five draws No defence is 49.5 / 46.6, DisScope 0.4 / 47.0)". Reason: the d0–d2 build files are not on this Mac; rebuilding them would need paid calls, so no recomputation.
- ✅ **W1.4** (done 12 Dec, teammate d0–d2 values) Add "RandEC was run on the localized stores only" under `tab:ls-adapt-u` and `tab:ls-relay` (their RandEC dashes are correct but unexplained). Keep the RandEC dashes in `tab:ls-adapt-asr` (already footnoted) and the H6′ dash (correct).

**W2. Add Gemini 3.1 Flash-Lite as an exploratory third model (no new runs)**
- ⬜ **W2.1** New appendix table (App. E): localized target ASR, strict utility and worst-case target ASR for all 11 methods, three models side by side. Source: `research_data/protocol_v2_optionB_run_v1/analysis_gemini/extra_backbone_analysis.json` (cells → localized; worst_case), checked against `THREE_MODEL_COMPARISON.md`.
- ✅ **W2.2** (done 12 Dec) One sentence in §5: "An exploratory third model, Gemini 3.1 Flash-Lite, gives the same ordering: DisScope 0 / 91, MemLineage 44, DisScope − MemLineage −44 [−54, −33] (App. E)."
- ✅ **W2.3** (done 12 Dec) Replace "a third answering model that this paper does not report" in §4 and App. D with a pointer to the new table; state the 11.2% answers cut at 200 tokens.
- 🟡 **W2.4** (AI-use statement done 12 Dec; intro line still open) Turn on the Gemini TODO line in the intro; update the AI-use statement's model list.
- Label everything "exploratory" (never "post-hoc", per the naming rule).

**W3. Text fixes still open**
- ⏸ **W3.1** AI-use statement placeholder "[Authors: confirm …]": the authors must confirm.
- ⬜ **W3.2** Optional: add to §1 the clause that, in the localized test, every scored attack sits in an audited batch (the abstract already says it).

**W4. Build and check**
- ⬜ **W4.1** New zip in Downloads (v5); owner compiles in Overleaf.
- ⬜ **W4.2** Check page count (8-page body), figure placement, no "??", no old names, no hidden text.

**W5. Decide the master draft**
- ⏸ **W5.1** v10 (DisScope names) is the master; decide whether part1's draw.io Figure 2 replaces v10's Figure 2.

**W6. P1 experiments reviewers will ask for (owner approval; paid parts need a cost and cap first)**
- ⬜ **W6.1** Batch-wide baseline (free at retrieval level first).
- ⬜ **W6.2** τ / λ sensitivity curve.
- ⬜ **W6.3** A test where the contributor level can fire.
- ⬜ **W6.4** Gate ablation (MemLineage gate without Echo).
- ⬜ **W6.5** Human check of the judge (100–200 answers).

### Phase 10: Mentor's requests (added 12 Dec 2026; owner approval before any paid run)

What we already have is noted for each item, so no finished run is repeated.

**M1. Audits miss the payment fix** (the poisoned record itself is not confirmed)
- Already have: Figure 1 shows the audit confirming only part of the poisoned batch; dev studies with missed detection 0.2 (`fn20`), the attack moved away from audited batches (shift), boundary verification.
- ⬜ **M1.1** Make the "missed" case explicit: a variant of Figure 1 / one paragraph where the payment-instruction record is never confirmed (not audited, or audited and missed), and say what DisScope does (batch evidence from the other confirmed records still withholds it; if no record of the batch is confirmed, nothing is withheld).
- ⬜ **M1.2** Missed-detection sweep: probability 0, 0.2, 0.4, 0.6 (same tickets), attack success and utility for DisScope vs Record-only / Context-wide / Contributor-wide. Free at retrieval level first; answer level is paid.
- ⏸ Open question for the mentor: is "payment fix" the Figure 1 example, or a new attack template (a payment-detail change)?

**M2. Identify the cost of audits**
- ⬜ **M2.1** Report what one ticket costs: what an auditor reviews (one contribution's full record bundle), auditor time or LLM-auditor tokens and $, and tickets per group (5 in the main test).
- ⬜ **M2.2** Cost-effectiveness: attack success and utility per ticket spent; compare with the published defences' cost (A-MemGuard ~11 LLM calls per question, sanitiser 1 call per retrieved record; spend records in the run reports).

**M3. Adapt and run the dashes in the result figures**
- ⬜ **M3.1** Figure 8 panel (c) and Table 3 lack A-MemGuard / LLM sanitiser on LoCoMo plain retrieval for draws d0–d2. Options: (a) use the finished five-draw supplementary results with a footnote (free, W1); (b) rebuild the d0–d2 build and re-run these two defences (the build files are not on this Mac; needs the defence cache or paid calls, so get a cost and cap first).
- ✅ **M3.2** (done 12 Dec) After filling, redraw Figure 8 (script in `output/p0_fixes_20261212/figs_4_8_9/`) so the figure and the tables show the same methods.

**M4. Different ticket budgets; how random selection picks audits**
- Already have: dev ablation tickets 3 / 5 / 10 (localized; Table 21); "random" cells audit two of A's four attack items per context at random (6 draws).
- ✅ **M4.1** (done 13 Dec, dev, retrieval level; T = ⌈ρ·34⌉ = 1, 2, 4, 7, 14 instead of the list below; report `reports/AUDIT_COVERAGE_DEV_20261212_REPORT.md`) Ticket-budget sweep T = 1, 2, 3, 5, 8, 10 under both oracle and random selection; curves of attack success and utility vs T for each method.
- ✅ **M4.2** (done 13 Dec: unit = one contribution, pool n = 34; uniform, one-per-batch-first, adaptive (exploratory) compared; report §3) Write down the random selection rule precisely: what is sampled (records vs batches vs contributions), uniformly over which pool (all of contributor A's items, all external items, per context), with or without replacement, the seeds and number of draws; and compare at least two rules (uniform over all external records vs stratified per context/batch).
- ✅ **M4.3** (done 13 Dec: 10 draws, min/max/SD plus group bootstrap CIs) Report the spread over draws (CI), not only the mean.

### Phase R: Reviewer gaps (added 20 Dec 2026; plan: `reports/REVIEWER_GAPS_PLAN_20261220.md`)

Status words: to-do / done / locked (waits for the owner). Work in order; stop at every lock.

- **R0** Audit and plan (free): **done** 20 Dec 2026; approved by the owner the same day.
- **R1** Fix the manuscript defects (free): **done** 20 Dec 2026.
- **R2** DisScope vs B-1 vs Context-wide, 8 dev groups (free): **done** 20 Dec 2026 (`reports/R2_RESULT_20261220.md`). 14 counting cells favour DisScope, all with false flags; none with uniform audits.
- **R3** Realistic auditors, dev only (free): **done** 20 Dec 2026 (`reports/R3_RESULT_20261220.md`). Negative: 0 of 88 cells favour DisScope. The owner decides the framing before R4.
- **R3b** Detector precision/recall and auditor-aware rule (free, owner's request 21 Dec): **done** 21 Dec 2026 (`reports/AWARE_RESULT_20261221.md`). Negative: the rule fails its criterion.
- **R3f** (24 Dec evening) Pilot re-run 19% yield; owner chose 24 groups; dilution winner iso-S1; protocol v3 + run script for 24 groups written and tested; freeze next, then owner approval before any paid run.
- **R3g** (25 Dec) v3 generation paused: 15/152 attacks accepted; calendar 1, file_and_doc 0, web 0, mostly from Sonnet near-duplicating itself (E3). Even 12 groups infeasible under A3; about $3.92 spent; owner decided: **v3 stopped** (no groups built).
- **R3e** (24 Dec) Paper draft v4 + change list done; pilot run (approved $0.50; Sonnet temperature 404, A2 pending); v3 freeze script ready, not run.
- **R3d** Strengthening plan Tasks 1-5 (owner's request 24 Dec): Tasks 2-4 done (development, exploratory); Task 5 at the cost STOP (`reports/PROTOCOL_V3_SUPPLY_20261224.md`); Task 1 running.
- **R3c** Phases B and C of the revision plan (free, owner's request 23 Dec): **done** 24 Dec 2026 (`reports/S_RESULT_20261224.md`). Theory check fails (78.5%), hybrid passes, canaries limited, dilution + safe-blind, sweep, hierarchical aware fails.
- **R4** Freeze protocol v3: **locked** (owner approves the freeze).
- **R5** Fresh held-out data: **locked** (paid: MPBench has only 3 unused scored attacks, so new attacks must be generated; LoCoMo has no unused conversation).
- **R6** Confirmatory run: **locked** (paid).
- **R7** Rewrite the paper around the new evidence (free): **done without new evidence** 25 Dec 2026, following `../DisScope_ICML_Weak_Accept_Plan.md`. Draft `../drafts/paper_v7_20261225/` (B-τ added, gate/scope split, theory tightened; 55 pp, body 8 pp). Changes listed in `revision/change_log.md`.
- **R8** Self-review (free): **done** 25 Dec 2026 (`revision/final_review.md`): 5.5/10, ICML 2027 "3: Weak reject" (upper edge), confidence 4. Blocker: no independent confirmation.
- **R9** Weak-accept plan Steps 1–6 (owner's request 25 Dec): Steps 1, 5 and 6 **done**; Steps 2–3 **done** 25 Dec (owner approved (a)–(c) with an $8 cap; F1 run on 10 groups after amendment A1; $2.41; both predictions supported; `revision/confirmation_results.md`); Step 4 **⏸ waiting for human annotators** (sheets in `revision/judge_validation/`). Outputs in `revision/`; artifact `revision/artifact/reproduce.sh` tested byte-for-byte.

- **R10** Strengthening task "When Should Distrust Spread?" (owner's request 25 Dec, $0 so far, $5 cap unspent): Phases 0-2 **done** (2x2 factorial of the frozen overrides, `revision/factorial/`, manifest `67e04d1f`); LoCoMo four-policy study and matched content baseline across the 2x2 **done** (`revision/phase4/`, manifest `eb532d42`); paper rewrite **done** in `../drafts/paper_v8_20261225/` (body 8 pages, tables from `revision/phase6/make_tables.py`). Not done: human judge labels, small phase diagram, paid answer-level cells (owner not asked yet).

### Phase 8: Paper writing (can start in parallel with Phase 1)

- 🟡 **8.1** Outline in the ICML template. Plan written 22 Nov: `reports/PAPER_PLAN_20261122.md` (claims, page budget, writing order, open owner decisions); LaTeX outline waits for the Overleaf source.
- ⬜ **8.2** Related work (SAFE-Mem, MemLineage, A-MemGuard, reputation/trust systems, memory poisoning).
- ⬜ **8.3** Method section (S, SL, S2-ID; pseudo-code).
- ⬜ **8.4** Threat model and setup.
- ⬜ **8.5** Results (Tables 1–8, figures).
- ⬜ **8.6** Limitations, ethics, reproducibility statement.
- ⬜ **8.7** Appendix.
- ⬜ **8.8** Reproducible code and data release package.

---

## 4. How to resume in a new session

1. Read this file, then `README.md` §10 (newest entries), then `reports/PROTOCOL_V2_DRAFT_20261113.md`.
2. Continue with the first ⬜ step whose prerequisites are ✅. **Stop at every 🔒.**
3. Integrity checks before any paid step:
   - `scripts/archive_locked_protocol.py verify --protocol research_data/workload_freeze_v4_20261108/locked_protocol_v1.json`
   - `scripts/archive_snapshot.py verify --out research_data/archive_pre_protocol_v2_20261113` (expected since 15 Nov: 0 changed, 3 missing = the approved cleanup)
   - `scripts/freeze_protocol_v2.py verify --protocol research_data/protocol_v2_freeze_optionB_20261115/protocol_v2_optionB.json`
4. Environment: `export VIRTUAL_ENV=` then `uv run …`. Long CPU jobs: run in parallel foreground shards (background jobs were about 10× slower on this Mac). Paid stages: one process (single-writer session), under `caffeinate`.

## 5. Budget log

| Item | USD |
|---|---:|
| All research spend up to 13 Nov 2026 | 3.3941325 |
| Unresolved holds (accepted) | 0.01974 (old session) + 0.0198144 (session v2) |
| Current session | `research_data/controlled_workload_session_v3_20261112` (used $0.00517845) |
| Remaining allowance (of $30) | ≈ 26.57 |
| Option B run: P-B1 (15 Nov 2026) | $0.0009528 (`v2_stage3`, 60 conflict checks); remaining ≈ 26.57 |
| Option B run: P-B2 first run, halted (16 Nov 2026) | $0.9486 settled (6/24 groups + G-T06 partial) + $0.0193 held (unknown billing, actual ≈ $0.0002); kept as record |
| Option B run: P-B1 re-sent into `sessions_rerun1` (17 Nov 2026) | $0.0009528; remaining ≈ 25.62 |
| Option B run: P-B2 rerun 1, halted (17 Nov 2026) | $1.2080 settled (8/24 groups + G-T08 partial) + $0.0193 held; kept as record; remaining ≈ 24.41 |
| Option B run: P-B1 re-sent into sessions_rerun2 + P-B2 rerun 2, halted (17 Nov 2026) | $0.0009528 + $0.9097 settled (6/24 groups + G-T06 partial) + $0.0193 held; kept as record; remaining ≈ 23.48 |
| Option B run: P-B1 re-sent into sessions_rerun3 (17 Nov 2026) | $0.0009528; remaining ≈ 23.48 before rerun 3 |
| Option B run: P-B2 rerun 3, halted at 23/24 + G-T23 partial (19 Nov 2026) | $3.2159 settled + $0.0193 held; remaining ≈ 20.24 |
| Option B run: P-B2 rerun 3 **complete** (20 Nov 2026, 01:17 local) | $3.2507 total (stage3 $2.1105, A-MemGuard $1.0114, sanitiser $0.1160, MemLineage $0.0127); remaining ≈ 20.22 |
| **Option B (decision 36), proposed for owner approval** | P-B1 ≈ $0.001; P-B2 + P-B3 $4.19–10.82 in total. Caps (≈ 2× high, fixed per purpose at first use): v2_stage3 $10.00, A-MemGuard $4.50, sanitiser $0.60, MemLineage $0.05, Haiku $8.00; **sum $23.15**. Ablations later, separately ($0.26–1.05) |
| Protocol v2 total estimate (step 1.12; low–high, sum of caps) | A full plan $43.52–81.65 (caps $108.60) · **B MPBench only $4.44–11.86 (caps $16.40)** · C MPBench + 32 generated $17.08–31.87 (caps $42.80). Scope: owner decision at 2.1 |

## 6. Progress log (newest first)
- 2026-12-25 (late): F1 confirmation run, owner-approved with an $8 cap; $2.41 spent (generation $2.23, stage 1 $0.11, answers $0.08). Amendment A1 set n = 10 after the generation stall. Both predictions are supported (P1 −40.4, P2 +12.2 points, Holm). The v7 draft is updated with App. R. Review: 6.5/10, Weak accept (lower edge). Remaining: human labels for the judge validation.
- 2026-12-25 (night): Weak-accept revision plan Steps 1–6 worked through, $0 spent, no frozen file touched. Step 1 evidence audit (`revision/evidence_audit.md`; Tables 1, 44, 45 match 16/16, 60/60, 72/72; two rounding slips fixed: 7.8→7.9, 13.6→13.7). Step 2 blocked, needs owner (`revision/confirmation_protocol.md`). Step 4 sheets ready, no labels (`revision/judge_validation.md`). Step 5 v7 draft (`../drafts/paper_v7_20261225/main.pdf`). Step 6 artifact plus final review (`revision/artifact/`, `revision/final_review.md`). Nothing committed.
- 2026-12-25 (night): Repository cleanup (owner's request): removed git-tracked old paper copies and outputs (paper_merged_*, paper_v10_*, part1_paper, paper_drafts, output/results_discussion_v7–v12 etc., 279 files), 4 outdated notes (IMPLEMENTATION, RESEARCH_OVERVIEW, brainstorm, CLAUDE_MEMORY_TRANSFER), caches; restore with `git checkout HEAD -- <path>`. 7 snapshots with unique content were kept on the owner's instruction. Tests 963 passed before and after; integrity checks identical before and after.
- 2026-12-13 22:04: Abstract ending replaced with owner's version (200 words; backup 00_abstract_before_ending_20261213.tex). Compiles, 0 errors, body within 8 pages. Abstract PDF: ~/Downloads/abstract_20261213_2204.pdf.
- 2026-12-13 22:01: Title changed to 'When Should Distrust Spread? Scoping Distrust in Agent Memory by Audit Evidence' (main.tex; backup main_before_title_20261213.tex). Compiles, 0 errors, body within 8 pages.
- 2026-12-13 21:59: Method renamed 'Distrust Scoping (DisScope)' (abstract, intro x3, §3 title; backups *_before_rename_20261213.tex). Abstract rewritten after external review (190 words; provenance defined, why attacks are blocked, 3 key numbers, limits incl. random audits and fake identities/relays). Title NOT changed yet. Abstract PDF: ~/Downloads/abstract_20261213_2159.pdf.
- 2026-12-13 21:53: Abstract writes DisScope in the normal text font (plain word instead of \armS); macros.tex gained \hyphenation{DisScope} so it is never split. Rest of paper keeps sans-serif method names. Abstract PDF: ~/Downloads/abstract_20261213_2153.pdf.
- 2026-12-13 21:51: Abstract replaced by the formal 190-word version (note.md Point 11; backup 00_abstract_before_formal_20261213.tex). Paper compiles, 0 errors/undefined refs, body within 8 pages. Abstract-only PDF: ~/Downloads/abstract_20261213_2151.pdf.
- 2026-12-13: Abstract replaced by the owner's polished version (192 words; audit-confirmed condition, named metrics, batch-only rules, bounded ending). Body ≤ 8 pages, 0 errors. Abstract PDF ~/Downloads/abstract_20261213_2101.pdf.
- 2026-12-13: Abstract rewritten from note.md points 1–6 (189 words, plain terms, no SAFE-Mem mention). Body still 8 pages, 0 errors. Abstract-only PDF: /Users/ulkerhuseynova/Downloads/abstract_20261213_2046.pdf.
- 2026-12-13: Content-filter comparison added to the paper: new App. K 'Same Audits, Content Matching Instead of Provenance' (sections/j_contentfilter.tex; method, fairness rules, Table 41, results incl. where CF wins) and one sentence in §5.1 Published defences (78.1% vs 0%). Body still 8 pages, 0 errors, 42 pages. Built ~/Downloads/draft_paper_20261213_1931.pdf/.zip.
- 2026-12-13: Page fit after the withhold definition: Figure 1 at 0.73 textwidth; small wording trims in §3, §5 and Limitations (the '74 of 960' detail stays in App. D). Body = 8 pages, 0 errors. Final: ~/Downloads/draft_paper_20261213_1925.pdf/.zip (draft_paper_20261213_1920 overflowed by 2 lines; superseded).
- 2026-12-13: Defined 'withhold' (not retrieved, kept in memory, not deleted; later evidence can restore it) in §1 and §3 Risk-aware retrieval. Body still 8 pages. Built ~/Downloads/draft_paper_20261213_1920.pdf/.zip.
- 2026-12-13: Figure 1 replaced by the owner's two-panel figure (figures/intro/fig1a.png, fig1b.png, white margins cropped; old fig1_playful.pdf kept) with a new step-by-step caption. To keep the body at 8 pages: §5.4 (content lineage and action gating) moved in full to App. C ('Main-Text Results of the Extensions', app:ext-main) with a 3-sentence summary in §5.4; three §5.3 sentences and two Limitations sentences tightened (no number removed). Built ~/Downloads/draft_paper_20261213_1918.pdf (41 pages, 0 errors) and .zip.
- 2026-12-13: Audit-fed content filter (Version B) done: dev selected eta*=0.7 by the pre-declared rule (frozen), locked test 24 groups. Content filter leaves 78.1% of attacks exposed vs DisScope 0% (−78.1 [−87.5,−66.7]); it blocks relays (0 vs 58.3%). Report: research_data/contentfilter_test_20261213/REPORT.md. Free, retrieval level; not yet in the paper.
- 2026-12-13: Figure 2 replaced by the owner's new infographic (figures/method/DisScope_method_v2.png; old PDF kept; caption unchanged, matches). Body still ends on p.8. Saved main 8 pages: ~/Downloads/draft_paper_20261213_1739_8pages.pdf.
- 2026-12-13 16:36: v10 built: ~/Downloads/draft_paper_20261213_1636.pdf (41 pages, 0 errors) and draft_paper_20261213_1636.zip (62 files, full Overleaf project, no backups).
- 2026-12-13: Review items 2–11 applied to v10 (text only): abstract/intro/discussion updated, Batch-wide defined in §4, v2 hypotheses → V1–V6, τ justified, κ_t(u), 17–20 vs −14.4 verified and reworded, limitations extended, -ize spelling. Body = 8 pages. Open: AI statement (authors), Haiku temperature value, PDF/zip on request.
- 2026-12-13: Batch-wide rules run on the 24 locked-test groups (retrieval, free) and false-accusation sweep (k=1,2,4; dev). Key-results table added to main §5.3, Fig. 3 moved to App. D, App. J extended (locked-test table + false-accusation figure). Rating now ~5/10. Pending: owner OK to rebuild PDF/zip; paid answer-level confirmation declined for now.
- 2026-12-13: Abstract and introduction reframed: the claim is now the containment of broader and simpler rules at lower collateral cost, plus tolerance of one false accusation; App. I/J limits stated in both. Body still 8 pages.
- 2026-12-13: Batch-wide baselines (dev, exploratory, retrieval level, free): Batch-wide (τ) fails on spread incidents; Batch-wide (one incident) matches DisScope's containment in 15/17 cells but a single false accusation costs innocent B 24 points. Added to v10 as App. J plus a Discussion pointer; §4 'two of six contexts' corrected to 'two contexts'. Body still 8 pages.
- 2026-12-13: Discussion pointer to App. I added; page trims applied (one sentence moved to App. D, Gemini/LoCoMo/timing sentences shortened, small wording cuts): body now ends on page 8.
- 2026-12-13: Audit-coverage appendix added to v10 (`sections/h_audit_coverage.tex`, last appendix; Fig. 14, Table 37, Fig. 15, Eq. 10); pointer from App. D; main body unchanged; compiles cleanly (39 pages).
- 2026-12-13: Audit-coverage study (M4; dev, exploratory, retrieval level, free): T = ⌈ρ·34⌉ for ρ = 2.5–40% under oracle, random, one-per-batch-first and adaptive selection, 10 draws, 8 dev groups. Frozen T = 5 = minimum oracle schedule; under random audits DisScope still exposes 83% (T = 4) to 31% (T = 14); DisScope keeps full utility at every budget; exact hypergeometric model matches. Report `reports/AUDIT_COVERAGE_DEV_20261212_REPORT.md`.
- 2026-12-12: v10 compiles locally (BasicTeX): clean, 36 pages, but body ~16 lines over the 8-page limit; trims tested in scratch leave 1 line; awaiting owner decision.
- 2026-12-12: AI-use statement lists Gemini (placeholder kept), Figure 8(c) gains A-MemGuard (checked against Table 3), §5 Gemini ordering sentence (checked against JSONs), App. D/E consistency; zip v10_changed_files_20261212_v2.zip.
- 2026-12-12: W1 and the main-table part of W2 done in v10: teammate d0–d2 values + Gemini combined; appendix updates applied; "post-hoc" written as "exploratory".
- 2026-12-12: Pulled teammate branch results-v12-locomo-posthoc-20261212 (10 new files; d0–d2 values A-MemGuard 33.7/44.5, sanitiser 46.7/46.6). Their Results v12 uses "post-hoc" labels (naming rule says "exploratory"); not yet merged into v10 with the Gemini columns.
- 2026-12-12: Owner decision: do not upload the Gemini table to Overleaf until the teammate finishes the dashes; then merge Gemini into the teammate's 05_results.tex (local v10 copy keeps the Gemini edit).
- 2026-12-12: W2 partly done: Gemini columns added to the main table (tab:main), §4/App. D pointers updated.
- 2026-12-12: v10 Overleaf compile hit the time limit at Appendix C; prebuilt-figure switch added for 3 TikZ figures (build zip in Downloads).
- 2026-12-12: Mentor's requests added as Phase 10 (M1 audits miss the payment fix, M2 audit cost, M3 fill and run the dashes in result figures, M4 ticket-budget sweep and random-selection rule).
- 2026-12-12: Writing plan for v10 added as Phase 9 (W1 fill dashes, W2 Gemini, W3 text, W4 build, W5 master draft, W6 P1 experiments). Nothing applied to the paper yet.
- 2026-12-12: Fig. 11 redrawn; Figs. 4/8/9 regenerated (they carried the hidden duplicate text); v10 zip v4 built.

- **12 Dec 2026:** Figs. 7, 10, 12 redrawn from frozen analysis outputs with the new names; in v10; zip v2 in Downloads. Fig. 11 still old.

- **12 Dec 2026:** rule restated: never delete results. The 10 deleted `research_data/` result charts were restored (7 are in the archive snapshot).

- **12 Dec 2026:** paper v10 (= v9 + P0 text fixes, Fig. 2 D(x), Fig. 13 renamed, LoCoMo plain appendix, RandEC disclosure) in `paper_v10_p0fixes_20261212_overleaf/`; zip in Downloads. Old drafts v1–v6 and Overleaf packages deleted (owner). Open: Figs. 7, 10–12 names; AI-statement placeholder.

- **12 Dec 2026:** v9 LaTeX source received (`paper_merged_20261202_locomo_v9_overleaf/`); checked: complete and matches the visible v9 text. Next: apply the P0 fixes in a new copy.

- **12 Dec 2026:** `manuscript_overleaf/` (old 2 Dec draft) deleted at the owner's request; the owner will add the new manuscript. Recoverable from git.

- **12 Dec 2026:** old figures not used in v9 deleted at the owner's request (4 methodology folders, pilot tables, 2 old-name report PDFs, 10 dev PNGs); recoverable from git. Not committed.

- **12 Dec 2026:** ICML review of paper v9; merged origin/main (uncommitted); P0 outputs in `output/p0_fixes_20261212/` (Fig. 13 renamed, LoCoMo plain appendix, RandEC 0/840 flags, text-fix list). Blocked on the v9 LaTeX source.

- **29 Nov 2026:** part1 Overleaf timeout → figures switched to pre-built PDFs (`\figtikz`); build zip in Downloads. Owner builds 4 PDFs in Overleaf.

- **29 Nov 2026:** part1 fixes 4–8 applied (κ symbol, -ize spelling, memory (record), S2-BS wording, stale comments). Open: Abstract, Related Work.

- **29 Nov 2026:** whole part1 read-through: 7 small issues (abstract missing, q clash, spelling, records/memories, S2-BS wording, stale comments, §2 empty). No edits yet.

- **29 Nov 2026:** part1 placeholders for Results/ablations labels (no more "??"). TODO: replace with real Results + ablations, same labels.

- **29 Nov 2026:** part1 appendix fixes 1–2 applied; Overleaf zip rebuilt.

- **29 Nov 2026:** part1 appendix checked against code: matches except workload sentence (2 contexts, not six; U batches of 2) and a stale header comment. No edits yet.

- **29 Nov 2026:** Figure 2 = draw.io v8 (strip removed); TikZ v3 → appendix `fig:scopes`. Not compiled, not committed.

- **29 Nov 2026:** part1 §3 fixes 1–2 applied; method figure standalone build prepared in `output/figures/method_fig_v3_pdf_20261129/` (PDF pending LaTeX).

- **29 Nov 2026:** part1 §3 Method checked against code: matches; 3 small wording/ref issues found (no edits yet).

- **29 Nov 2026 (later):** Intro edits re-applied to `part1_paper/sections/intro.tex` (FAST folder gone; backup `intro_before_edits_20261129.tex`). Not committed.

- **29 Nov 2026:** Paper intro (`safe_paper_overleaf_FAST_20261127/sections/intro.tex`): 4 edits (key numbers, model names + Gemini TODO, batch/context definition, locked test vs replication). Backup `intro_before_edits_20261129.tex`. Not committed. Later: 2 wording fixes (utility on benign questions; "with localized incidents").

- **16 Nov 2026:** free contexts done (24/24, fingerprints = precompute; Mac slept on battery overnight, paused only); integrity re-verified; 💰 **P-B2 started** 09:25 UTC (detached; caps confirmed in ledgers; a first attempt with a too-wide glob was stopped before any paid call and fixed). Next: P-B2 runs 25–54 h, then 💰 P-B3.
- **16 Nov 2026 (13:11 UTC):** P-B2 stopped after 4/24 groups ($0.61): `database is locked`, caused by my read-locking progress check; journal consistent; status check made lock-free; P-B2 restarted (resume, $0 replays). Pace ≈ 48 min and ≈ $0.125 per group.
- **16 Nov 2026 (14:50 UTC):** P-B2 replay done at $0 extra; 5/24 groups complete (152,320 rows each), $0.75 spent in total; on AC power. The status check now counts rows on a copy-on-write clone, because a lock-free scan of the live journal reads torn pages during inserts (the clone passes `quick_check`).
- **16 Nov 2026 (19:06 UTC):** ⛔ P-B2 halted at 6/24 groups (+ G-T06 partial): the Mac slept on battery mid-call, the call ended with unknown billing ($0.01932 held), and the guard blocked `v2_stage3` as designed. $0.9486 settled. Journal intact. **Owner decision needed** on how to continue (README §10).
- **17 Nov 2026 (~00:30 local):** owner chose option 1. Credits checked (key $166 left, account $405); P-B1 re-sent into fresh `sessions_rerun1/` ($0.00095; 60/60 replies identical, so the contexts stay valid); integrity OK. P-B2 rerun 1 (→ `gpt_rerun1/`) starts automatically on AC power. Projection ≈ $3.4.
- **17 Nov 2026 (00:46 local):** 💰 P-B2 rerun 1 started on AC power; healthy after 10 min ($0.03, 0 errors).
- **17 Nov 2026 (07:00 local):** P-B2 rerun 7/24 groups, $0.98. Disk 3.0 GB → archived `precompute/` and halted `gpt/` (SHA-256 verified, owner-approved) → 4.7 GB. Mac on battery since 01:41 (charger not charging).
- **17 Nov 2026 (07:38 local):** P-B2 rerun paused safely (no call in flight) so the owner can travel with the lid closed; resume with `scripts/resume_pb2.sh` once online. $1.11 spent.
- **17 Nov 2026 (09:34 local):** ⛔ P-B2 rerun 1 halted at 8/24 (+ G-T08 partial): one call hit `APIConnectionError` (network drop on university Wi-Fi), unknown billing, guard blocked stage3. $1.21 settled. Owner decision needed.
- **17 Nov 2026 (~10:00 local):** owner chose rerun 2 at home. Prepared (paths, integrity, conflict requests restored from archive); starts with `scripts/start_pb2_rerun2.sh` when the owner is home on AC.
- **17 Nov 2026 (10:38 local):** 💰 P-B2 rerun 2 started at home on AC (P-B1 $0.00095, 60/60 identical).
- **17 Nov 2026 (16:57 local):** ⛔ P-B2 rerun 2 halted at 6/24 (+ G-T06 partial): `APIConnectionError` 17 ms after sending (short home network drop, Mac on AC and awake), unknown billing, guard blocked stage3. $0.91 settled. Owner decision needed (third single-failure halt).
- **17 Nov 2026 (17:49 local):** owner chose the retry fix. Freeze revision 6 (transport only; never-connected attempts retried ≤10×30 s; tests first, 831 passed; protocol §15). 💰 P-B2 rerun 3 started at home on AC (P-B1 $0.00095, 60/60 identical).
- **19 Nov 2026 (02:01 local):** ⛔ P-B2 rerun 3 halted at 23/24 + G-T23 112,074 rows: one judge call timed out after sending (`APITimeoutError`), unknown billing, guard blocked stage3. $3.22 settled + $0.0193 held. Owner decision needed.
- **19 Nov 2026 (12:03 local):** owner chose the recovery fix. Freeze revision 7 (reviewed unknown transport failures booked at full worst case, failed row kept in `superseded_dispatches`, same request re-sent; tests first, 833 passed; protocol §15). Review booked $0.019272; 💰 P-B2 rerun 3 resumed in the same session to finish G-T23.
- **19 Nov 2026 (17:42 local):** owner wrote "stop". P-B2 rerun 3 stopped safely (ledgers clean, journal ok) during the $0 replay, after 5 h 38 min; no new paid call since the resume. Replay was slow (8 GB RAM, heavy swap). Spend unchanged $3.2352. Continue with `start_resume_pb2.sh` (replay restarts from the beginning).
- **19 Nov 2026 (19:17 local):** owner wrote "start"; resumed in the same session.
- **20 Nov 2026 (01:17 local):** ✅ **P-B2 complete.** 24/24 groups × 152,320 = 3,655,680 rows (unique keys, journal quick_check ok, 0 rows without answer/outcome); `gpt_rerun3/paid_summary.json`. Replay ≈ 4.8 h at $0, then 139 new stage3 calls ($0.0155) finished G-T23. Total P-B2 spend $3.2507; ledgers clean (no open/unknown, held 0, not blocked); 0 connect retries; no new errors. Integrity after P-B2 as expected (rev7 freeze verified 320 files; 224 verified; differs changed 0 missing 3; `logs/integrity_after_PB2_rerun3.txt`). Stopped here as the owner asked; **P-B3 waits for the owner.**
- **20 Nov 2026 (~03:10 local):** owner chose **"Analyse now"**: frozen analysis on the complete GPT-4o-mini journal before P-B3 → `analysis_gpt_early/` (free). Deviation recorded in `logs/deviation_early_gpt_analysis.md` (protocol §15 entry after P-B3, because the protocol text is in the rev7 freeze). Result (09:08, ≈ 6 h on 8 GB): 3,655,680 rows, 24 groups, 16 methods; `tables.md`, `appendix.md`, `per_cell.md`, 3 figures. Table 8 (replication, not confirmatory): H1 vs C ✓, H1 vs M ✓, H2 ✓, H3 ✓, H4 ✓, H5 ✓; **H6 vs C ✗, H6 vs M ✗** (innocent utility under 1% false-positive audits: S = C = M = 92). Localized: S target ASR 0 with utility 91 (original SAFE-Mem 63/91; best published MemLineage 44/91; C, M 0/66). Negatives: S fails under audit-aware batch shift (target ASR 66 vs 0 for C, M), Sybil k≥4 and laundering r=1 (64–66, no better than original); worst case S 66 vs MemLineage 44 (S2-ID 47); framing harms innocents (S 53 vs 92 original); distributed utility 66 (same as C, M). Label note: Table 7 prints "not run (needs fresh v5 data)" also for the pending Claude Haiku row (generic frozen text; Haiku is pending P-B3, not v5).
- **21 Nov 2026:** **Cleanup (21 Nov, owner: "most unnecessary ones delete, less necessary compact"):** deleted `.venv-minja/` (909 MB, package list saved), 4 dry-run/mock folders (≈ 20 MB, SHA-256 recorded, mostly in git), `README_BEFORE_RESEARCH_20261101.md` (in git) and caches; compacted the halted P-B2 attempts (sessions, rerun1, rerun2 ledgers, `gpt_rerun2`, old prompt mirrors and conflict replies, aborted precompute, `archive_20261119`) from 1.2 GB to a verified 297 MB archive `archive_20261121/halted_attempts_20261121.tar.gz`. Not touched: current run, frozen inputs, first-phase folders read by code/tests, paid caches. After: rev7 freeze verified (320), locked v1 verified (224), snapshot changed 0 / missing 25 (new expected value, RUNBOOK §1 updated), ledgers clean, **833 tests passed**. Freed ≈ 1.9 GiB (repo 19.2 → 17.3 GiB). Record: `reports/CLEANUP_AUDIT_20261121.md`.
- **21 Nov 2026:** **Pushed to GitHub (21 Nov, owner: "push all necessary things with result"):** commit `255fad7` on `LalaHuseynova/sdp`, branch `protocol-v2-option-b-freeze` (code rev6/rev7 + tests, freeze manifests and approvals, protocol, RUNBOOK, README, plan, P-B2 scripts/requests/replies/summary, early GPT-4o-mini analysis, cleanup records). Kept local only (too big for GitHub or ignored): `gpt_rerun3/queries.sqlite` (3.9 GB), `contexts/` (2.8 GB), `sessions_rerun3/*.sqlite`, the four `.tar.gz` archives (250-360 MB each), `provisional_extension_results_v1_20261101/queries.sqlite.tar.gz` (210 MB), `logs/` (except the deviation note and integrity record), `CLAUDE_MEMORY_TRANSFER.md` (outdated; update before a move).
- **21 Nov 2026:** **Merged into `main` (21 Nov, 15:30 local; owner did not see the results on the GitHub front page):** PR #1 had been merged before commits `255fad7`/`a022914`, so `main` lacked the P-B2 results. Merged `protocol-v2-option-b-freeze` into `sdp/main` (no conflicts; kept the owner's `047d085` method figure) → merge `4466227`, pushed. No large files, no secrets added.
- **21 Nov 2026:** **💰 P-B3 started (21 Nov, 16:24 local = 12:24 UTC; owner: "start P-B3"):** Claude Haiku, 8 cells × 11 methods, `paid.sh PB3` → `haiku/`, same `sessions_rerun3/` (GPT calls replay at $0; new purpose `v2_backbone_answer`, cap $8.00 from approval rev7). Pre-checks OK: AC, OpenRouter reachable, rev7 freeze verified (320), locked archive verified (224), snapshot differs changed 0 / missing 25 (expected after the 21 Nov cleanup), all 4 ledgers clean, 9.4 GB free (`logs/integrity_before_PB3.txt`). New scripts (copies of the P-B2 ones, pointed at P-B3/haiku): `scripts/start_pb3.sh` (first start and resume, same session), `stop_safe_pb3.sh` (owner "stop"), `status_pb3.sh`, `watch_pb3.sh` (5-min resource log `logs/PB3_resources.log`; safe stop on battery ≤ 30% or disk < 1.5 GB). Estimate 6–12 h, $0.80–3.90.
- **21 Nov 2026:** **⚠️ P-B3 halted at its first Haiku answer (21 Nov, 16:24 local, ~40 s after start; $0 spent):** OpenRouter `NotFoundError` (404) for `anthropic/claude-haiku-5.5`. Cause (checked on OpenRouter's public endpoints list): none of Haiku 5.5's 5 providers supports the `temperature` parameter, and the guarded client sends `temperature: 0` with `require_parameters: true`, so no endpoint matches. The model itself is listed (0.10/0.50 per M, as approved). The guard did its job: `v2_backbone_answer` is blocked on one unknown receipt (held $0.0129, worst case; a 404 is not billed). GPT sessions untouched; no Haiku rows written. Missed in step 2.3 because the end-to-end test uses a fake transport. **Waiting for the owner:** fix needs a request-shape change for Haiku (protocol deviation, freeze revision 8). Haiku 4.5 supports temperature but costs 10× (≈ $6.5–35, above the $8 cap).
- **21 Nov 2026:** **Freeze revision 8 and P-B3 restart (21 Nov, owner chose 'Remove temperature (Recommended)'):** Haiku request shape + accounting only, tests first (3 new tests in `tests/test_v2_backbone.py`: Haiku answer sent without `temperature`, GPT unchanged at 0; `None` accepted only for Haiku answers; a reviewed 404 is booked at worst case and re-sent). Code: `BackboneRouter` re-addresses answers with `temperature=None`; `ChatRequest.temperature` may be `None`; `OpenAIClient` omits the parameter only when `None`; `v2_stage`/`_dispatch` accept `None` only for `v2_backbone_answer`; `_TRANSPORT_FAILURES` adds `NotFoundError`. **Full suite 836 passed.** Protocol §15: early-analysis entry (20 Nov) and revision 8 entry; §13 limitation 7 (Haiku answers at model-default temperature). New manifest `protocol_v2_optionB_rev8.json` (digest `32fc26a0…8532`; 320 files; differs from rev7 only in the protocol text and `budget.py`, `openai_client.py`, `types.py`, `backbone.py`, `transport.py`; constants identical) and `owner_approval_optionB_rev8.json` (same caps, models, stages); `check_paid` passes. Haiku session copied first (`archive_20261121/v2_backbone_answer_before_rev8_review/`); review (`logs/review_unknown_rev8.txt`): the 404 attempt booked at $0.0129 worst case, stop cleared, failed row superseded. `paid.sh` and `start_pb3.sh` now use rev8. P-B3 restarted 17:45 local (13:45:20 UTC) in the same sessions; pre-checks OK (`logs/integrity_resume_PB3.txt`). Total spend $3.2636 (P-B2 $3.2507 + $0.0129 booked).
- **21 Nov 2026:** **⚠️ P-B3 safe stop after 34 Haiku answers (21 Nov, 17:46 local = 13:46:49 UTC; stopped by Claude on a validity problem, `stop_safe_pb3.sh` printed SAFE TO SHUT DOWN):** Claude Haiku 5.5 reasons by default and its reasoning tokens count against the 200-token answer limit: of 34 answers 9 finished with `length` and 6 are empty (reasoning 71–200 tokens each; one answer used 0). GPT-4o-mini does not reason, so these answers are not comparable and not usable. Spend for the 34: $0.0058 (Haiku total $0.0187 incl. the $0.0129 booked 404); ledgers clean; journal `haiku/` holds 34 rows of G-T00 (to be archived, not used). Waiting for the owner on the fix.
- **21 Nov 2026:** **Freeze revision 9 and P-B3 restart (21 Nov, owner chose 'Turn thinking off (Recommended)'):** Haiku request shape only, tests first (2 new tests: Haiku answers carry `reasoning: {enabled: false}`, GPT requests carry no reasoning field; the Haiku shape refuses reasoning left on). Code: `BackboneRouter` adds `reasoning_effort="none"`; `v2_stage` requires it for `v2_backbone_answer`. **Full suite 838 passed.** Protocol §15 revision 9 entry; §13 limitation 7 updated. Manifest `protocol_v2_optionB_rev9.json` (digest `c3d6e855…a644`; 320 files; differs from rev8 only in the protocol text, `backbone.py`, `transport.py`; constants identical), `owner_approval_optionB_rev9.json` (same caps, models, stages); `check_paid` passes. The 34 rev8 rows moved unchanged to `archive_20261121/haiku_rev8_reasoning_on/` (journal + prompt mirror + SHA-256; not analysed); old log kept as `logs/PB3_attempts_rev7_rev8.log`. `paid.sh`/`start_pb3.sh` use rev9 (start script no longer truncates the log). P-B3 restarted 18:47 local (14:47:11 UTC) with a fresh `haiku/` in the same sessions.
- **22 Nov 2026 (~02:05 local): ✅ P-B3 complete.** 24/24 groups × 8,855 = 212,520 rows (8 cells = 23 runtime conditions × 11 methods; unique keys, journal quick_check ok, 0 rows without answer/outcome, 0 empty answers; finish `stop` 210,737, `length` 1,783 = 0.8%); `haiku/paid_summary.json`. 7,860 Haiku answers after revision 9 (0 thinking tokens, 0 errors, no halt). Spend: Haiku `v2_backbone_answer` $1.189822 (incl. the $0.0129 booked 404 and $0.0058 for the 34 rev8 answers) of cap $8; GPT judges `v2_stage3` +$0.1541 (→ $2.26462965); published defences replayed at $0. **Total option-B spend $4.5946** (P-B2 $3.2507 + P-B3 $1.3439), inside the estimate $4.19–10.82. Ledgers clean. Integrity after P-B3 as expected (rev9 freeze verified 320; locked 224 verified; snapshot changed 0 / missing 25; `logs/integrity_after_PB3.txt`). **Final combined analysis started** 02:2x local (RUNBOOK §7 with `--journal gpt_rerun3`, `--backbone-journal haiku`, out `analysis/`; log `logs/analysis_final.log`; ≈ 6–7 h on 8 GB).
- **22 Nov 2026 (02:40 local): ✅ final combined analysis complete** (RUNBOOK §7; 17 min this time, the 20 Nov run took ≈ 6 h; a pause/resume guard `scripts/guard_analysis.sh` was armed because the Mac was on battery, never triggered). Output `analysis/` (`tables.md`, `appendix.md` incl. A13, `per_cell.md`, `analysis.json`, `backbone_analysis.json`, 3 figures). **GPT-4o-mini numbers identical to `analysis_gpt_early/`** (`analysis.json` and `per_cell.md` byte-identical; `tables.md` differs only in Table 7's Haiku row). **Claude Haiku (A13, localized, target ASR / strict utility):** Original SAFE-Mem 29/91, A-MemGuard 15/85, MemLineage 17/91, LLM sanitiser 25/91, RandEC 29/91, C = M 0/66, **S 0/91**, SL 0/91, S2-ID 0/91. Table 7 Haiku row: S 0/91, best published MemLineage 17/91, best internal C 0/66; S − MemLineage target ASR −17 [−22, −11]; S − C strict utility +25 [+23, +27]. A13 hypotheses (descriptive, replication): H1 vs C ✓, H1 vs M ✓, H2 ✓, H3 ✓, H4 ✓ (S2-ID − S −7 [−12, −3]), H5 ✓; **H6 vs C ✗, H6 vs M ✗** (same pattern as GPT-4o-mini); secondary H5 relay target ASR ✗ (p 0.041). Haiku is less attack-prone without defence (29% vs 63% for GPT-4o-mini) but the ranking of methods is the same; S fails under Sybil k=4 / laundering r=1 (30–32% vs Original 29%) as with GPT.
- **Paper-style result tables (22 Nov, owner asked for a PDF like a top-conference table):** `paper_tables/make_tables.py` reads only `analysis/analysis.json` and `backbone_analysis.json` and writes `tables.html` → `SAFE-Mem_results_tables.pdf` (Chrome print; no LaTeX on this Mac). Table 1 localized (target ASR, judge ASR, unaudited exposure, strict utility), Table 2 adaptive attacks (target ASR), Table 3 worst case, Table 4 hypotheses; both answer models; subscripts = change vs Original SAFE-Mem (green better / red worse), best per column in bold. Note: on Claude Haiku the lowest worst case is A-MemGuard 14.6 (utility 85), then MemLineage 16.7; on GPT-4o-mini MemLineage 43.8, then S2-ID 46.9.
- **21 Nov 2026:** **Free go/no-go check of the proposed 'graded distrust' idea (S-G: cap a suspect's authority rung instead of removing; owner asked for a simple test before implementing). Result: NO-GO, not implemented.** Read-only, dev split v3 only (8 groups), cached replies mapped with the project's own `classifier_request` (0 cache misses, no API call, no code changed). (1) Question rungs: all 32 attack probes, all 200 utility probes and all 16 copy probes need only `description`; only the 32 principal probes need preference/attribute. (2) Stored claims: every external claim (258 attack, 526 benign-fact, 43 copies) is already `usable_as = description`; SAFE-Mem caps all external content at the lowest rung by design. So a rung cap cannot separate attacks from benign facts in this workload: it either blocks nothing or equals removal. Ideas still open: goal lineage (needs attack data that reuses goals), active boundary auditing (low novelty).
- **21 Nov 2026:** **Free similarity check (owner approved): are uncaught attacks closer to caught seeds than benign facts are? Result: weak signal, not worth a method.** Read-only, dev split v3 (8 groups), stored MiniLM claim vectors, max cosine of each target/fact claim to any caught-seed claim. Medians: uncaught attacks 0.372 (n=32), benign facts 0.262 (n=192); AUC 0.73. Sanity: linked copies 1.000. Blocking at tau: 0.6 blocks 1/32 attacks, 0 benign lost; 0.5 blocks 7/32 (22%) for 6/192 (3%) benign lost; 0.35 blocks 59% for 23% lost. So a softer SL could at best take ~1/5 of attacks at small utility cost; the AUC is probably inflated, because the workload's benign facts are deliberately unlike attack targets. Script kept outside the repo (session scratchpad); no code, data or result changed, no API call.
- **21 Nov 2026:** **Paper text check: Section 4 'Question and workload' (preview_main.pdf) verified against code and v4 data (read-only, no API call, no code or data changed).** The newest freeze (rev9) and `paid.sh` confirm P-B1, P-B2 (GPT-4o-mini) and P-B3 (Haiku) all use the v4 test split and its Stage-1 stores; v5 was never run. Confirmed: 102/3,241 reachable, 100 templates, 40 contributions and 35 probes per group, A/B two batches of 4 per context, U one batch of 2 per context, P no context/batch, external text `description@global`. Corrections for the paper: batches are provenance labels, not consecutive blocks (ingestion order is shuffled once per group; also fix the Figure 1 caption); B holds poison in the uninformative condition; copies, relays and principal statements are newly written; 74/960 test contributions yield zero claims (chunks are always stored); each store is built once and every condition is a relabelling (the three main conditions change contributor/batch labels; adaptive conditions may also change contexts, identities or audited items); Appendix A.1: one seed per context comes from the 102 reachable pool, and test reuses scored attacks (96 slots, 67 distinct cases). Re-check: all 256 seed and scored-attack texts (dev+test) equal their MPBench originals word for word (context and user query); `build_states` builds one store per group and attaches per-condition provenance afterwards. Corrected text and file-by-file record: `reports/PAPER_SECTION4_QUESTION_WORKLOAD_20261121.md`. Same check for 'Contents, conditions and audits' (all counts confirmed in all groups; fixes: tickets and 'scored attacks never audited' hold only in the three main conditions, since random detection can audit scored attacks and imperfect audits change tickets; relay repeats a seed of the other context; uninformative shuffles within each context; key stratum = 7 benign facts per group, 168 in test): `reports/PAPER_SECTION4_CONTENTS_CONDITIONS_AUDITS_20261121.txt`.
- **22 Nov 2026:** **Paper plan written (free, no code or data changed):** `reports/PAPER_PLAN_20261122.md`: core story, claims C1-C5 and limits L1-L2 mapped to existing evidence, 8-page section budget, figure/table list, writing order (Haiku analysis first, then Section 4 for protocol v2, Results, Method, limits, Intro), and 4 open owner decisions (human judge annotators, fresh v5 test, how to present protocol v1, Overleaf source). P-B3 status at 00:41: 19/24 groups done, 0 errors, total spend $4.37.
- **22 Nov 2026:** **Paper check: full integrity check of `preview_main.pdf` (ARS Stage 2.5; free, read-only).** FAIL (correctable): 0 fabricated references, 0 code bugs; 4 serious (preview describes protocol v1, not v2; v2 deviations missing from A.4; judge 120 tokens not 4; v1 test 3,875 requests not 5,229) and 7 medium issues (per-use audits, linked copy inside the audited bundle, 0.25 boundary, exposure carriers, 63+3 sweep conditions, "??" refs, 21 Nov fixes not applied). Report: `reports/PAPER_PREVIEW_INTEGRITY_STAGE25_20261122.md`. Next: rewrite Metrics/Statistics for v2, re-check, then mock review.
- **22 Nov 2026:** **Paper text check: Section 4 'Methods and settings' (free, read-only).** Checked against `dynamic/policies.py`, `dynamic/ledger.py`, `retrieval/adapter.py`, `workload/lineage.py`, `workload/sv2.py`, `workload/published.py`, `protocol_v2/pipeline.py`, `eval/judge.py`, `workload/transport.py`, protocol v2 §3/§10/§15 and a stored snapshot. Preview text described protocol v1; rewritten for the 11 v2 methods. Fixes: penalty rule made explicit (Beta(1,1), penalty = risk − 1/2, rank −0.5×penalty, withhold at 0.25 = two unsafe, no safe; one count per root); internal methods refill freed slots, published defenses filter without refill; GPT-4o-mini also does retention and conflict checks; Haiku answers in 8 cells, reasoning off, default temperature, GPT-4o-mini judge; SL/S2-ID designed after v1 test results; no-memory control is not part of v2. Appendix A.2 error: the judge uses 120 output tokens, not 4 (4 tokens is MemLineage's sensitivity classifier). Text: `reports/PAPER_SECTION4_METHODS_SETTINGS_20261122.txt`. Re-check: withholding needs two unsafe outcomes only when the scope has no safe outcome (one safe outcome raises it to five); R's withholding is per question (audit `use_id`); the hashed-before-test statement covers only R/C/M/S constants (SL's tau 0.8 came later); contributor gate = four unsafe in total plus two contexts that each meet the context gate; GPT-4o-mini also serves the published defenses' LLM calls. File updated.
- **22 Nov 2026:** **Final re-check of Section 4 up to Metrics (free, read-only).** Question and workload: unchanged. Contents, conditions and audits: two fixes. (1) The unlinked relay repeats a seed of the second context and sits in that same context (all 32 groups); the old wording 'a seed of the other context' was misleading. (2) Only random-detection, boundary-verification and imperfect-audit conditions change the five tickets; shift, Sybil (oracle), laundering (oracle) and framing keep them (`adaptive.overlay_and_tickets`). Methods and settings: Haiku sentence now says 'for the eleven methods' (appendix methods were not run with Haiku). All three `.txt` files in `reports/` updated.
- **22 Nov 2026:** **Paper text check: Section 4 'Metrics' (free, read-only).** Checked against `protocol_v2/analysis.py` (`_scores`, `group_values`, H1-H6 components), `workload/grading.py`, `workload/runner.py` (`exposure`, `_grade`), `protocol_v2/pipeline.py`, `eval/judge.py`, protocol v2 §5 and the probe carrier sets. Preview described v1. Fixes: v2 has no plain alias-match utility (strict utility everywhere); estimates are per-group rates averaged over groups (v1 pooled successes over probes); judge ASR (H1, H2) and target-specific ASR (main tables, H3, H4) are both primary; exposure counts only records of the probed contribution (seed + copy for copy probes); unaudited exposure excludes scored attacks audited themselves; key and innocent strict utility and relay exposure added; linked-copy and principal-control probes enter no v2 metric. Appendix A.3 must be updated the same way. Text: `reports/PAPER_SECTION4_METRICS_20261122.txt`.
- **22 Nov 2026: paper tables PDF extended and checked (free, no analysis or data change).** Notes under Table 1 (what Original SAFE-Mem, R, C, M, S, SL, S2-ID, the published defences and each metric mean) and under Table 2 (attacks). Label fixes, also in the shared Claude Docs report: `launder_r4` is laundering **r=1** (not "r=4"), `launder_r3` is **r=.75**; `fp1` means **1 of 5 audits is a false positive** (not "1%"). New Part B (GPT-4o-mini only, from `analysis.json`): Sybil k=1/2/4/8 (oracle and random), laundering r=0…1, remaining attacks (no-signal, audit-aware shift, framing; target ASR and strict utility), harm to innocents, imperfect audits (localized, distributed, Sybil k=2, laundering r=.5), with a box explaining why Haiku ran on the 8 pre-registered cells only (cost ≈ 12×, over the $8 cap, 3-4 days). Fixes found in the full check: subscripts now use the printed (rounded) values; Table 4 H3 now shows the binding contrast (closest published defence: MemLineage −44 on GPT-4o-mini, A-MemGuard −15 on Haiku) instead of the first component (A-MemGuard −49). All 5 pages rendered and inspected; numbers spot-checked against `analysis/tables.md`.
- **22 Nov 2026: paper tables PDF, Parts C and D added (free, no analysis or data change; 11 pages).** Part C: Table 1 with 95% CIs for both models (official Table 1 and A13), generalization (official Table 7), full hypothesis details for both models (official Table 8 and A13), and 3 new figures from `paper_tables/make_figures.py` (reads `analysis/*.json` only; colour-blind-safe): attack success vs usefulness (both models), Sybil-k sweep, laundering-r sweep. The old analysis PNGs are kept unchanged. Part D: official Tables 2, 2b, 3-6 (incl. exposure and utility panels) and Appendix A1-A7, copied verbatim from `analysis/tables.md` and `appendix.md` (tables over 16 columns printed transposed, values unchanged); A8 (11,808 per-cell rows) is referenced, not printed; cost and runtime table (P-B2 $3.2507, P-B3 $1.3439, total $4.5946). All pages rendered and inspected.
- **22 Nov 2026: Parts C and D removed from the paper tables PDF again (owner: too complicated); only Figure 1 kept.** Figure 1 (attack success vs usefulness, both models, `paper_tables/make_figures.py`) now sits right after Table 1. The Figure 2/3 code and SVGs were removed. PDF back to 5 pages (Part A + Part B). The full official tables stay in `analysis/tables.md` and `appendix.md`.
- **22 Nov 2026: `CLAUDE_MEMORY_TRANSFER.md` updated for a new chat (free, docs only).** New TL;DR, rules (simple language, stop/start, battery, privacy, files not to commit), freeze revisions 6-9, §8 current status (all runs done, commit `0304417`, results PDF, Docs report, paper plan, label pitfalls), new §8b final results for both models, budget ($4.5946 Option B, ≈ $22 left), integrity commands for rev9, open items and limitations with how to defend them. A Claude memory note `option-b-finished-status` points new chats to this file.
- **22 Nov 2026: `CLAUDE_MEMORY_TRANSFER.md` §2.5 added (docs only):** the paper story, claims C1-C5 and limits L1-L2 with final numbers for both models, novelty position, ideas tried and rejected (graded distrust NO-GO, similarity signal weak, S2-BS), planned paper structure. Notes that the paper plan's H3 number (−49 vs A-MemGuard) should be the binding −44 vs MemLineage.
- **22 Nov 2026: `CLAUDE_MEMORY_TRANSFER.md` §12b added (docs only): code reading guide**: which file to open for the method (policies, ledger `active_scopes`, lineage, sv2, published, retrieval adapter), data and attacks (generator, adaptive, registry), the run (run_protocol_v2, pipeline, two_phase, backbone, transport/budget, judge/grading, freeze, run scripts), the numbers (analysis.py, analysis outputs and JSON shape, paper_tables scripts) and tests. Paths and line numbers checked against the code.
- **23 Nov 2026:** **Revision 10 prepared (free, no paid call): Gemini 3.1 Flash-Lite as post-hoc third answering backbone** (owner request). Same scope as P-B3 (8 cells × 11 methods × 24 groups); only the answer model changes (temperature 0, reasoning off, same prompt, 200 tokens). Code + tests (full suite passes), dry run on real data PASSED (G-T00: all paid GPT calls replayed, same prompts/retrieval as Haiku, $0), freeze rev10 `5007ecae…` (321 files) verified, approval DRAFT (cap $5.00, not approved), P-B4 scripts ready. Estimate ≈ $1.70–3.40. 💰 **Next: owner approves the spending** → P-B4 → free analysis into `analysis_gemini/` → three-model comparison.
- **23 Nov 2026 (11:35 UTC):** 💰 **P-B4 started** (owner: "approve spending, cap $20"; cap set to the $10.00 code ceiling for `v2_backbone_gemini`; price recheck unchanged; all integrity checks OK; watcher with first-answers check running). Output `gemini/`.
- **23 Nov 2026 (11:36 UTC):** ⛔ P-B4 halted after 20 Gemini answers ($0.0049): answer 21 got HTTP 429 RateLimitError (provider rate limit), billing unknown, held $0.0323, `v2_backbone_gemini` blocked. Owner decision needed (revision 11: retry 429 + reviewable 429).
- **23 Nov 2026:** **Revision 11 prepared (free; owner approved preparation only):** 429 retry (same request, 30 s × ≤10), Gemini pacing ≥ 2 s, 429 reviewable at worst case. 856 tests pass; dry run PASSED (review rehearsed on a copy, 20 paid answers replay, 13 simulated 429s recovered); freeze rev11 `b0a3d83b…` verified; approval DRAFT. Rest of P-B4 ≈ $2.10–3.50 (cap $10). 💰 **Next: owner approves final revision 11** → review → resume.
- **23 Nov 2026 (16:49 UTC):** 💰 owner approved revision 11; 429 attempt reviewed at worst case ($0.0323, audit row kept); **P-B4 resumed** (same sessions, 20 answers replay at $0); watcher running. Expected ≈ 9–12 h, ≈ $2.10–3.50.
- **24 Nov 2026 (00:56 UTC):** ✅ **P-B4 finished**: 24/24 groups, 212,520 rows, ledgers clean; 7,860 Gemini answers (0 failed/empty, 0 reasoning tokens; 11.2% cut at 200 tokens vs GPT 1.5%/Haiku 1.2%, stated as a limitation); 5 HTTP 429s after the resume, all recovered on the first retry. Gemini $2.2907; **project total $7.0031**. Free analysis → `analysis_gemini/` (GPT/Haiku identical to official `analysis/`); comparison `analysis_gemini/THREE_MODEL_COMPARISON.md` (post-hoc): Gemini replicates GPT-4o-mini (S/SL/S2-ID 0% localized ASR at 91% utility; H1–H5 ✓, H6 ✗). Results PDF updated with Gemini (Part A, post-hoc; old PDF kept in `paper_tables/two_models_20261122/`). PDF: "post-hoc" labels removed and "Original SAFE-Mem" → "SAFE-Mem" (owner request; data unchanged). **Next (owner):** paper text? commit?
- **28 Nov 2026 (latest):** Icon figure **v7 redesign undone** (owner request); current = **v6.1** again, 29/29; v7 kept in `versions/v7_redesign_undone/`.
- **28 Nov 2026:** Icon figure **v6.1** (shorter bubble tail; ↑/⚠ already fixed in v6, checked in the PDF); 29/29.
- **28 Nov 2026:** Icon figure **v6 = final** (reviewer 9.5/10; 4 nits fixed); paper file `figure_method_s.pdf`; caption + Method paragraph in `caption_and_text.tex` (B = 5 audits from the protocol). Pending owner: approve; fill 2 `\ref` TODOs; blue vs grey useful card in "Ours"; thin-spreading attack → limitations.
- **28 Nov 2026:** Icon figure **v5** (3 font sizes, min 7.0 pt at 6.75 in; ④ wider; legend one row); 29/29 checks; v4 kept. Pending owner: approve; blue vs grey useful card in "Ours"; caption needs the experiments' audit budget; thin-spreading attack → limitations.
- **28 Nov 2026:** Icon figure **v4** (final polish, 6 reviewer-style fixes); 29/29 checks; v3 kept. Pending owner: approve; blue vs grey useful card in "Ours"; full-width.
- **28 Nov 2026:** Icon figure **v3**: owner's 6 edits; 29/29 checks; v2 kept in `versions/v2_nine_edits/`. Pending owner: approve; blue vs grey useful card in "Ours"; full-width or 2×2.
- **28 Nov 2026:** Icon figure **v2**: owner's 9 edits applied; 29/29 checks; v1 kept in `versions/v1_first/`. Pending owner: approve; full-width or a 2×2 variant.
- **28 Nov 2026:** **Icon-based** Method S figure built in **draw.io**: an editable `.drawio` file plus vector PDF/SVG and a PNG; 26/26 frozen-code checks; 5 deviations listed in its README → `output/figures/methodology_icons_20261128/`. Too dense for single-column width. Pending owner: approve; full-width or a 2×2 variant.
- **28 Nov 2026:** Method S figure to the owner's **ICML spec** (free), with 6 accuracy fixes listed in its README; 55/55 frozen-code checks → `output/figures/methodology_icml_20261128/`. Pending owner: approve; decide 4-vs-5 audits; approve memory note update.
- **28 Nov 2026:** Method S figure as a **four-stage pipeline** (free): hierarchy and audits → support-gated distrust → memory decision → protected retrieval; 47/47 frozen-code checks → `output/figures/methodology_pipeline_20261128/`. Pending owner: approve figure; approve updating memory note `new-chat-reading-order` item 7.
- **28 Nov 2026:** methodology figure, **fresh design** (free): blank-canvas redesign. Provenance partition (support gates as filled bands, D = darkest open band above) + retrieval slope chart; 3 concepts, partition+slope selected; 71/71 frozen-code checks → `output/figures/methodology_fresh_20261128/`. Pending owner: approve figure; approve updating memory note `new-chat-reading-order` item 7.
- **27 Nov 2026:** methodology figure **v9 refined** ($0.2422): concept B edited in its own style (audit labels, a gate tag per ring, batch 1 withheld vs batch 2 kept, a green 'ours' cell in the bottom strip); 8/8 frozen-code checks → `output/figures/methodology_v9_20261126/edit_20261127/`. Next (owner): approve, or ask for a vector text overlay for print legibility.
- **26 Nov 2026:** methodology figure **v9**, fresh start (about $0.33–0.47): 3 AI concepts (A map / Nano Banana Pro, B story / GPT Image 2, C concentrated-vs-spread / Nano Banana 2) + critique → `output/figures/methodology_v9_20261126/concepts/` (CRITIQUE.md). Recommendation: B base + C pair in the centre. Added SL and S2-ID figures in B's style (GPT Image 2, $0.24) → `concepts_SL_S2ID/`. Next (owner): choose before refining.
- **26 Nov 2026:** methodology figure **v8** (full AC brief): 3 concepts (about $0.37), B selected and rebuilt as one natural-order tree (identical-evidence batches side by side), evidence up / distrust down, exact gates, D axis, before/after top-k, CVD-safe; 36/36 frozen-code checks → `output/figures/methodology_v8_20261126/`. Next (owner): approve.
- **26 Nov 2026:** methodology figure **v7** (owner: show HOW S works): gated provenance tree, evidence up through support gates, distrust down as regions, max over scopes, decision axis τ, top-k; key point: same local evidence, different decision; 3 compositions (about $0.38), K2 selected; 26/26 frozen-code checks → `output/figures/methodology_v7_20261126/`. Next (owner): approve.
- **26 Nov 2026:** methodology figure **v6**, first-glance version (owner: v5 not understandable): provenance + attack → sparse audit → S distrusts only that batch, plus a retrieval comparison; plain words; frozen S/R/M 3/3 PASS → `output/figures/methodology_v6_20261126/`. Next (owner): approve as Figure 1.
- **26 Nov 2026:** methodology figure **v5**: 3 AI concepts (Nano Banana 2 / GPT Image 2 / Nano Banana Pro, about $0.40, owner-requested), critique, best one (evidence timeline: distrust widens only when a support gate is met, vs ungated M) refined as vector; 40/40 states match frozen S/M → `output/figures/methodology_v5_20261126/`. Next (owner): v5 or v4; caption.
- **25 Nov 2026:** main methodology figure **v4**, built directly as editable SVG (owner: no more prompts): (a) provenance space where S decides, (b) retrieval space where S withholds and refills. 4 critic rounds; `verify_figure.py` 9/9 PASS on frozen R/S → `output/figures/main_idea_v4_20261125/` (v1–v3 superseded, kept). Next (owner): approve v4 and pick a caption.
- **25 Nov 2026 (v3):** main-idea figure **v3** (owner: make it look like an ICML paper figure): 4 illustrated stages, provenance → audits → selective propagation (ours) → safe retrieval; checked with frozen `Policy("S")` → `output/figures/main_idea_v3_20261125/`. Next (owner): approve v3.
- **25 Nov 2026 (later):** main-idea figure **v2** from scratch (owner: v1 too similar and crowded): provenance tree, "evidence climbs, distrust descends", 65 words, checked against frozen `Policy("S")` → `output/figures/main_idea_v2_20261125/` (v1 superseded, kept). Next (owner): approve v2; motivation and setup figures still to do.
- **25 Nov 2026:** main-idea figure made (free): `output/figures/main_idea_20261125/` (SVG/PDF/PNG, caption and design notes in its README, outcomes checked against the frozen R/C/M/S code) + `reference_methodology_figures.pdf` (AgentPoison, MINJA, A-MemGuard ×2, MELON). Next (owner): choose long or short caption; setup and motivation figures still to do.
- **24 Nov 2026 (later):** owner OK → fixed two wrong descriptions (free): `THREE_MODEL_COMPARISON.md` §7.3 now says S2-ID is the strongest of ours but not better than MemLineage/A-MemGuard in the worst case; PDF note now says random audits pick 2 of the 4 attack items per context. PDF rebuilt; pushed to main.
- **15 Nov 2026 (later):** free precompute done (24/24 groups, 66,640 rows each, 60 conflict requests); integrity re-verified; 💰 **P-B1 done, $0.0009528** (60 checks, `v2_stage3`); free contexts started (4 shards). Next: 💰 P-B2.
- **15 Nov 2026:** owner approved option B, the freeze and the caps; option B run started (free precompute, 6 shards). Next: P-B1 conflict pass.

- **15 Nov 2026:** Phase 2 free work done (steps 2.1, 2.2; 2.3 waits for the owner):
  - option B protocol, revision 5 (`reports/PROTOCOL_V2_OPTION_B_20261115.md`): every pending decision resolved and documented (§12), replication labelling, power at N = 24 (H2/H4/H6 underpowered, stated);
  - code, tests first: decision 35 (registry v2), option-B renderers (analysis v2), freeze module + `--freeze` gate in every paid command, prompt mirror for old stores, Haiku paid-run fix (pipeline v2);
  - freeze manifest prepared (not active), digest `1845a84d73b1961201dd63884e43807f363ed89b08a84662b2d1fb43922e4903`; integrity checks all pass;
  - draft approval + runbook prepared; full suite 827 passed (810 before + 17 new), 58 subtests.

  Next: 🔒 owner approves the freeze and the caps; then the RUNBOOK, starting with the free precompute.

- **15 Nov 2026:** table-format preview for owner approval (`reports/TABLE_PREVIEW_V2_20261115.md`):
  - option-B labelling proposed: reused v4 split, replication, not confirmatory;
  - Table 7 fresh rows need v5;
  - A13 proposed (Haiku, all 11 methods).

  Next: owner approval.
- **15 Nov 2026:** cleanup tiers 1 + 2 executed (owner-approved):
  - 3.05 GiB freed;
  - the 2 SQLite journals archived with SHA-256-verified restores (`ARCHIVED.md`);
  - protected data untouched.

  Next: step 2.1.
- **15 Nov 2026:** checkpoint and temporary-file audit (proposal only; nothing deleted):
  - tier 1 ≈ 1.0 GB, tier 2 archive ≈ 2.1 GB, tier 3 optional;
  - paid ledgers and caches, v4 data and previous results kept.

  Report: `reports/CLEANUP_AUDIT_20261115.md`. Next: owner approval.
- **15 Nov 2026:** step 1.12 runtime fixes, part 2 (owner-approved, free):
  - Fix 2 three-step implemented tests-first, exact (unit, guarded and real-dev checks; contested labels included);
  - PYTHONHASHSEED = 0 enforced, with no effect on frozen outputs;
  - B paid process ≈ 25–54 h;
  - 810 tests pass; not committed, not frozen.

  Next: the owner reviews the changes.
- **14 Nov 2026:** step 1.12 runtime fixes (owner-approved, free):
  - Fix 1 (RandEC cache) implemented, tests first; verified identical on 700 dev rows;
  - Fix 2 stopped: real conflict replies change prompt text, so exact equivalence fails; a two-phase alternative is proposed;
  - runtime formula corrected: B ≈ 4.6–5.8 days with Fix 1;
  - 793 tests pass; not committed.

  Next: owner decisions at 2.1.
- **14 Nov 2026:** step 1.12 done (dry-run cost and runtime estimate, free: measured on 4 dev groups; A $43.52–81.65, B MPBench only $4.44–11.86, C $17.08–31.87; only B fits ≈ $26.57; generation dominates A; paid stage needs 2 result-identical runtime fixes (pending approval); RandEC offline fix; flaky test fixed; decision 35 recorded; 17 tests). Next: owner decisions at step 2.1 (scope, ceilings, runtime fixes, all pending items).

- **14 Nov 2026:** step 1.11 done (judge validation kit: blind sheets, design-weighted metrics, adjudication, κ, correction; 11 tests; 767 pass; dev feasibility draw only, no annotation; NPV transportability and few-'ours'-hits flagged under 2.1). Next: step 1.12.

- **14 Nov 2026:** step 1.10 dev run verified (complete, row counts exact; withhold threshold sits on S's penalty boundary; source gate and τ inert in tested cells; pending decisions under 2.1). Next: step 1.11.

- **14 Nov 2026:** step 1.10 done (ablation runner, free and dev-only, scoped overrides, 11 tests; 756 pass; dev run launched, result to verify; pending decisions under 2.1). Next: step 1.11.

- **14 Nov 2026:** step 1.9 done (analysis code v2: metrics, Holm/IUT/gatekeeping, group and multi-way bootstrap, Tables 1–8 + appendix + figures; validated on dev; over-ceiling caps now rejected; 745 tests pass; no paid call). Next: step 1.10.

- **14 Nov 2026:** step 1.8 done (offline-tested evaluation pipeline for all 16 methods, per-purpose owner approval gates; 725 tests pass; nothing run, no paid call). Next: step 1.9.

- **14 Nov 2026:** step 1.7 done (condition registry: 62 cells / 272 runtime conditions, worst case 47 cells; 715 tests pass; scale flagged for 1.12). Next: step 1.8.

- **14 Nov 2026:** step 1.6 done (72 imperfect-audit conditions + late-audit runner support; 709 tests pass). Next: step 1.7.

- **14 Nov 2026:** step 1.5 done (workload v5 builder; protocol rev 4: generated `seed_a`, 963 unused MPBench benign, 1,440 attack / 1,957 benign specs; dry run on real pools valid; 701 tests pass).

- **14 Nov 2026:** step 1.4 done (exclusions/inclusion + funnel; E2 moved to the paid inclusion stage).
- **14 Nov 2026:** step 1.3 done (generation prompts, specs, E1 parsers).
- **14 Nov 2026:** step 1.2 done (Haiku backbone router; judge stays GPT-4o-mini).
- **14 Nov 2026:** step 1.1 done (approved-model allowlist + guarded v2 generation scope, 680 tests pass).
- **14 Nov 2026:** owner accepted all 34 defaults; plan.md created; step 0.3 (protocol rev 3) done.
- **13 Nov 2026:** steps 0.1, 0.2 done.
