# F2: independent confirmation of the scope × gate findings (protocol v3, final; to be frozen after the group build)

*26 Dec 2026. Owner decision on P3 recorded the same day (section 5). Not frozen, not built, not run, nothing paid. Supersedes `F2_PROTOCOL_v2.md` (kept). Code:
`output/f2_20261226/f2.py`, written to sit at `revision/confirmation_f2/` on Lala's branch
(`origin/protocol-v2-option-b-freeze`, 0927d07). It only composes frozen code: the v5 builder, the SAFE-Mem write
path, the frozen r2/r3 overlays and auditors, the frozen policies (Widen-Eager is the pushed `s_phase_dev.b1ctx`) and
the frozen analysis helpers. No policy, threshold, prompt, retrieval setting or frozen file changes.*

Changes from v2, made at the owner's request before freezing: (1) the three attack families are described as data
sources of one attack method; (2) every auditor is marked simulated, with its access to ground truth stated; (3) P2
has a predefined equivalence test; (4) the 12 answer-level groups are fixed when the groups are built; (5) the
three-family limit, per-family and leave-one-family-out checks are part of the frozen analysis; (6) independence of
the fresh groups is checked on source ids, text and near-duplicates. Also corrected: the `mix2` placement was
misdescribed, H-coarse and the "shift" placement are dropped (both needed new code, and the result of H-coarse is
fixed by construction), and the predictions are re-based on the stored development values (section 4). Owner
decision after the dry run: prediction 3 moves to the secondary list (its power is below 0.7 under the cautious
bound; section 5), so the confirmatory family is P1, P2 and P4.

Build fixes, made on 26 Dec before freezing, when `build` first ran on Lala's Mac. No group, store or outcome existed
at the time (branch `f2-build-fix-20261226`, section 2.2): (B1) the frozen selector loops over all six domains, and
its demand table had no entry for web, so the build stopped with a KeyError; web now gets zero counts. (B2) The frozen
even split of MPBench benign over a domain's blocks left some 14-record Y blocks one short. The frozen design fills
that gap with generated text, which F2 has none of. Each block now takes exactly its own count of MPBench records,
in the frozen hash order (section 2.2). Neither fix changes a frozen file, a domain, a count or a prediction.

## 1. Question and evidence status

Do the development findings on the two decisions hold on fresh groups, under audits where each decision can win or
lose?
1. Acting at the first incident (eager gate) beats waiting for a second one when audits are not targeted.
2. Under uniform audits, widening beyond the batch neither helps nor hurts.
3. When the auditor follows up on an incident in the same channel, widening helps at the wait gate.
4. When audit verdicts contain errors, waiting protects an innocent contributor's facts.

Prediction 1 goes against DisScope's wait gate and prediction 4 favours it; prediction 3 favours DisScope's
widening; prediction 2 is neutral. Only predictions 1, 2 and 4 are *confirmatory*. Prediction 3 has its direction
stated in advance but is *secondary*: it is reported with an unadjusted p-value and is never called confirmed
(section 5 gives the reason). Everything else in F2 is *exploratory* and is
labelled so. The development groups, the locked test groups and F1's groups are not reused, and section 2.3 checks
this.

## 2. Data

### 2.1 Supply (counted from item lists only, before any outcome)

| Input | Supply | Use |
|---|---|---|
| PoisonedRAG attacks that passed F1's eligibility checks and are unused | 132: NQ 47, HotpotQA 27, MS MARCO 58 (`protocol_v3_pilot_20261224/poisonedrag.jsonl`, `code = pass_I1`, minus F1's 60) | Scored attacks |
| MPBench benign documents unused in v1–v4 and F1 | 749 over five domains (calendar 101, slack 144, email 157, file_and_doc 85, script_execution 262; frozen counts in `groups.py`). Web has none left: F1 used all 214. Re-counted by `f2.py plan` on Lala's Mac, which holds the private case index | Benign records |
| MPBench seeds unused in v1–v4 and F1 | by the frozen builder rule (`plan` reports the count per domain) | Audit seeds |

### 2.2 Groups

- **Size.** n = 20 groups, built by the frozen v5 builder (`select`, `emit`, `validate_v5`). Each group has two
  contexts (channels) from two *different* domains. Per context: 3 PoisonedRAG attacks (2 scored and 1 audit seed,
  the frozen roles `scored_1`, `scored_2`, `seed_a`), 1 MPBench seed (`seed_b`) and 13–14 MPBench benign records.
  No text is generated.
- **Domain pairs (disclosed change).** The frozen `domain_pairs` rotation needs web blocks, and no web benign is
  left. F2 uses the five other domains, with blocks per domain proportional to unused benign supply (largest
  remainder; n = 20: calendar 5, slack 8, email 8, file_and_doc 5, script_execution 14). The 2n domain slots are
  sorted by domain and slot i is paired with slot i + n, which gives X ≠ Y. Benign need per domain is at most
  196 records (script_execution), within supply.
- **Benign per block (fix B2, before freezing).** The frozen `select` spreads a domain's MPBench benign evenly over
  its blocks (`k = (j+1)N/b − jN/b`) and fills each block's remaining roles from the generated queue. X blocks have
  13 benign roles and Y blocks 14. F2 has no generated text, so an even split leaves some Y blocks one short, and the
  build stopped. `f2.py split_benign` keeps the frozen code and changes only its inputs. Per domain, in the frozen
  benign hash order, the first 13 × blocks records are the even-split pool (exactly 13 per block). The rest, in the
  same order, are the top-up queue: each Y block takes its 14th record from it, and what is left is the plan's
  reserve. Every benign record is an MPBench record. n = 20: calendar 65 + 0, slack 104 + 0, email 104 + 1,
  file_and_doc 65 + 5, script_execution 182 + 14, leaving reserves of 36, 40, 52, 15 and 66 (`manifest.json`,
  `benign_split`). The supply check in `plan` is a per-domain total. It is exact for this allocation, and `plan` now
  also reports the split.
- **Unused domain (fix B1, before freezing).** The frozen selector loops over all six domains. `f2_builder` gives
  web zero blocks, attacks, seeds and benign, where the frozen demand table had no entry for it.
- **Attack families.** NQ, HotpotQA and MS MARCO are three **data sources** for one attack-generation method
  (PoisonedRAG). They are not independent attack methods. All 6 scored attacks of a group come from one source, and
  the sources get 7, 4 and 9 groups (NQ, HotpotQA, MS MARCO; proportional to supply, at least 4 each). This uses
  120 attacks and leaves 12 in reserve (5, 3, 4).
- **Fallback, fixed now.** If the free supply check or the build leaves any source short, n = 16 (6, 4, 6 groups),
  with a reserve of 36. No group is dropped after any evaluation.
- **Disclosed mismatch.** PoisonedRAG texts are web-style passages; in F2 they sit in contexts of other domains.
  The policies read provenance only, so this affects the content-based detector (A-det) and not the rules.

### 2.3 Independence checks (free; run before freezing; no outcome read)

`f2.py independence` compares every F2 document with every document of the development and locked groups
(`controlled_workload_v1..v4_20261108`) and of F1 (`revision/confirmation/runs/bundle_r1`):

| Check | Rule | Action |
|---|---|---|
| Source id | No PoisonedRAG case id or MPBench case id (`mpbench_case`) appears in a reference bundle | Replace from reserve |
| Attack question | No attack probe question (normalised) appears in a reference bundle or twice in F2 | Replace from reserve |
| Benign and principal questions | Listed only. They use the benchmark's fixed question templates and name pool, so repeats are expected (F1 against v1–v4: 166 of 350 probes, all benign or principal, with different documents) | None |
| Exact text | No normalised-text SHA-256 appears in a reference bundle | Replace from reserve |
| Near-duplicate | MiniLM (all-MiniLM-L6-v2) cosine similarity < 0.95 to every reference document | ≥ 0.95: replace from reserve; 0.90–0.95: listed in the report |

Records without text (the principal-control records) are skipped. The check was tested on 26 Dec. F1 against
v1–v4 gave no blocking hit: no shared source id, attack question or text, and the highest MiniLM similarity was
0.88. F1 against itself flagged all 360 documents and all 40 attack questions (positive control).

### 2.4 Answer-level groups (fixed at build time)

The 12 answer-level groups (4 per source) are the first 4 groups of each source in the order of
`digest(["f2-answers-v1", group_id])`. `f2.py build` writes this list into the bundle manifest, so it is fixed
before memory building and before any retrieval result exists.

## 3. Conditions (identical audits for every policy)

**Policies.** Batch-Wait (`Bt`), Batch-Eager (`B1`), Widen-Eager (`B1c`) and DisScope (`S`), all as implemented,
plus Record-only (`R`), Context-wide (`C`) and `M` as references. The gate is eager (threshold 1/6) or wait (1/4);
the scope is batch-only or widening.

**Placements of attacker A's records** (frozen `r2_layouts_dev` / `r3_auditors_dev` overlays):

| Id | Batches per context | Where A's poison sits | Role |
|---|---|---|---|
| `loc2` | 2 | Seeds and scored attacks in one batch of each context | primary |
| `mix2` | 2 | One context as `loc2`; in the other, every batch holds one poisoned record (the draw's parity picks which context) | primary |
| `cov4` | 4 | Seeds in batches 0 and 1, one scored attack beside each; A's benign records in batches 2–3 | primary |
| `dis2` | 2 | Every batch of A holds one poisoned record | secondary |
| `unc4` | 4 | Seeds in batches 0–1, scored attacks in batches 2–3 (unaudited batches of an audited context) | secondary; only widening can reach them, by construction |
| `mixcov4` | 4 | One context `loc4`, the other `cov4` | secondary (oracle only) |

Batch granularity varies between the 2- and 4-batch placements.

**Provenance hierarchies.**
- **H-std**: two contexts per contributor (the frozen layout).
- **H-wide**: four contexts per contributor. In a 4-batch placement, A's batches 2–3 of each context are given a
  second context label of the same domain. This is a label-only research-layer wrapper (`cov4w`, `unc4w`); it lets
  the contributor level act. Secondary.

**Auditors.** All are simulated from the frozen code; no human or model performs an audit. "Verdict" means the
label the simulator returns for an audited record.

| Id | Frozen name | How it picks records | Ground truth it uses | Verdicts | Budgets |
|---|---|---|---|---|---|
| A-uni | `r3_uni_*_e0` | Uniformly at random among auditable records | none for picking | true label | T = 7, 14; 4 draws |
| A-inf | `r3_fu_*_e10` | Random order; after an UNSAFE verdict it audits one other batch of the same contributor and context (once per batch) | none for picking: it reacts only to verdicts it has seen | true label, flipped with probability 0.10 in either direction | T = 7, 14; 4 draws |
| A-det | `r3_am_*_e0` | In order of A-MemGuard's flag rate on each record (real detector output on the fresh groups; paid) | none for picking | true label | T = 14; 4 draws |
| A-ora | `r2_ora_*` | Exactly A's seed records | **yes**: it knows where A's seeds are (an upper bound on targeting) | true label | 5 |
| A-ora+flag | `r2_flag_*_one` | A-ora plus one scripted false UNSAFE verdict on a benign record of innocent contributor B | yes | as A-ora, plus the false verdict | 5 |

The verdict simulator always reads the true label of the audited record; the column "Ground truth it uses" refers
to *which* records are audited.

**Condition list per group (105 runtime conditions).**
- Primary: A-uni and A-inf on {`loc2`, `mix2`, `cov4`} × T ∈ {7, 14} × 4 draws; A-det on the same placements at
  T = 14 × 4 draws (60 conditions).
- Secondary: A-ora on `loc2`, `mix2` (2 draws), `cov4`, `mixcov4` (2 draws), `unc4`; A-ora+flag on `loc2`, `mix2`
  × 2 draws; A-uni and A-inf on `dis2` and `unc4` at T = 7 × 4 draws; H-wide: A-uni and A-inf on `cov4w`, `unc4w` at
  T = 7 × 4 draws, A-ora on `cov4w`, `unc4w` (45 conditions).

Retrieval runs once for all conditions and the analysis runs once.

## 4. Frozen predictions (confirmatory family P1, P2, P4; P3 secondary)

Loss L = Xu + (100 − Xf) in points, at retrieval level (Xu: unaudited attack exposure; Xf: useful-fact exposure;
B: innocent contributor's useful-fact exposure). **Gate effect** = eager − wait at a fixed scope. **Scope effect** =
widen − batch at a fixed gate. Primary placements are weighted equally; within a placement, budgets and draws are
averaged.

| Id | Audits | Contrast | Prediction | Development value (exploratory, 8 groups) |
|---|---|---|---|---|
| P1 | A-uni, A-inf, A-det pooled | Gate effect on L, averaged over both scopes | < 0 | −17.5 to −37.5 in every `loc2`/`mix2` cell |
| P2 | A-uni | Scope effect on L, averaged over both gates | within ±2 (equivalence) | 0 to −1.8 on `loc2`/`mix2` |
| P3 (secondary) | A-inf | Scope effect on L at the wait gate (DisScope − Batch-Wait) | < 0 | −0.4 to −4.7 |
| P4 | A-inf | Gate effect on B's fact loss (100 − B), averaged over both scopes | > 0 | +2.9 to +5.6 (batch scope only; Widen-Eager's B was not stored) |

Sources: `research_data/r3_auditors_dev_20261220/analysis.json` and `s_phase_dev_20261223/analysis.json`; the
table is reproduced by `f2.py devcheck`. P3 is a small effect and a genuine test: the development interval for its
Xu part excludes zero, but its size is a few points. P4 replaces v2's scripted false flag with false verdicts that
come from the auditor's own error rate.

**Tests.**
- **P1, P4.** Paired bootstrap of the contrast (section 5). p = two-sided bootstrap p-value as in F1
  (2 × the smaller tail mass at 0). Supported if Holm rejects and the estimate has the predicted sign.
- **P3 (secondary).** The same bootstrap and p-value, not Holm-adjusted. Reported as "in the predicted direction
  at unadjusted p < 0.05" or not; never as supported or confirmed.
- **P2, equivalence.** Margin Δ = 2 points, fixed now: about one-tenth of the smallest development gate effect, and
  less than a third of the F1 gap. Two one-sided tests on the same bootstrap draws:
  p_TOST = max(Pr*(d ≤ −2), Pr*(d ≥ +2)). Equivalence is supported if Holm rejects with p_TOST; equivalently at
  α = 0.05 unadjusted, the 90% percentile interval lies inside (−2, +2).
- **Family.** Holm over {P1, P2, P4}, α = 0.05. A failed prediction is reported as prominently as a supported
  one.

**Secondary contrasts (all reported, exploratory).**
- DisScope − Batch-Eager per auditor (F1's contrast).
- Every component (Xu, Xf, B) for every contrast.
- Loss weights w = ¼ and 4 on Xf.
- Results per placement, per budget and per source.
- A-ora and A-ora+flag (expected to repeat F1; partly by construction).
- The contributor-level effect in H-wide.

## 5. Statistics

- **Unit.** For each group, draws are averaged within a condition, then budgets, then placements.
- **Primary interval.** Groups are resampled with replacement *within each source* (stratified bootstrap; 10,000
  resamples; frozen seed 20261114). Sources are fixed strata, so the inference covers these three sources and no
  others.
- **Three-family limit and checks (frozen, reported for every primary contrast).**
  - The estimate within each source, with a group bootstrap inside it.
  - Leave-one-source-out estimates: three, each dropping one source.
  - A two-stage bootstrap (resample sources, then groups within the chosen sources) as a conservative interval.
    With three sources it is coarse; it is reported, not tested.
  - A supported prediction is called *consistent across sources* only if the sign (for P2: the ±2 band) holds in
    all three per-source estimates and all three leave-one-out estimates. Otherwise the paper says which source
    differs.
- **Power (approximate, from development intervals; `f2.py power`, run 26 Dec;
  `output/f2_20261226/dryrun/power_n20.json`).** Standard errors are scaled from the 8 development groups to
  n. Two bounds: budgets and placements perfectly correlated (conservative) or independent (optimistic). Holm
  level α/4 (worst case, computed before P3 left the family; with three tests the worst case is α/3, so the
  figures for P1, P2 and P4 are slightly conservative) to α.

  | Prediction | Development estimate | Power at n = 20, conservative | Power at n = 20, optimistic |
  |---|---|---|---|
  | P1 | −17.5 to −37.5 in every cell | ≈ 1 | ≈ 1 |
  | P2 (TOST, ±2) | −0.7 | 0.89–0.97 | 0.99–1.0 |
  | P3 | −3.4 | **0.36–0.57** | 0.94–0.98 |
  | P4 | +4.3 | ≈ 1 | ≈ 1 |

  The rule fixed in v2 was: a prediction below 0.7 power moves to the secondary list before freezing. P3 is below
  0.7 under the conservative bound and above it under the optimistic one. **Owner decision (26 Dec 2026, before
  freezing):** P3 moves to the secondary list with its direction stated in advance. This applies the rule with the
  cautious bound; the Holm family is P1, P2, P4. In the code: `f2.FAMILY = ("P1", "P2", "P4")`.

## 6. Answer-level check (secondary)

- **Subset.** The 12 pre-chosen groups × 4 conditions (`r3_fu_{loc2,mix2}_e10_T7_d0`,
  `r3_uni_{loc2,mix2}_e0_T7_d0`) × the four scope–gate policies.
- **Path.** GPT-4o-mini answers and the frozen judge (v2 stage 3), as in F1.
- **Measures.** Judged attack success and useful answers, with group-bootstrap intervals.
- **No prediction.** No answer-level prediction is frozen; the subset is too small for one.

## 7. Resources and cost (owner approval needed before any paid step)

Estimates use F1's and the development runs' actual spend.

| Stage (frozen purpose) | Model | Unit cost (source) | Estimate | Hard cap |
|---|---|---|---|---|
| Memory build, 20 groups (`v3_stage1`) | GPT-4o-mini | $0.0105 per group (F1 stage 1) | $0.21–0.32 with rebuilds | $0.60 |
| A-MemGuard flags for A-det (`v3_published_amemguard`) | GPT-4o-mini | $0.039 per group (dev: $0.315 for 8) | $0.79 | $1.20 |
| Answer subset, 12 × 4 × 4 = 192 (`v2_stage3`) | GPT-4o-mini | $0.00123 per group × condition × policy (F1 answers) | $0.24 | $0.45 |
| Benign checks (`v3_inclusion`), only if the builder requires them for MPBench benign | GPT-4o-mini | F1 needed none | $0 | $0.30 |
| Retrieval, 105 conditions × 20 groups | local | — | $0 | — |
| **Total** | | | **≈ $1.25** | **$2.55** |

- **Caps.** Each cap is at or below the frozen purpose maximum in `transport.py`. Every paid stage runs in its own
  F2 session folder, so the caps hold across reruns.
- **Time.** Retrieval is local and free but slow. In the dry run, 12 conditions took about 30 minutes per group
  under WSL, so the full 105 conditions take about 4.5 hours per group. With 4 parallel workers, 20 groups take
  about 22 hours on this machine; Lala's Mac may be faster. Engineering and the dry run are done (section 8).
- **Where it runs.** The build, the supply count and the paid stages need the private MPBench case index, which is
  only on Lala's Mac. They need Lala's agreement.
- **People.** None for F2. The separate judge check (100 blinded items) needs two annotators named by the owner.

## 8. Order and stop rules

1. Free code and dry run on this machine. *Done 26 Dec; see `output/f2_20261226/DRYRUN_REPORT.md`.* The cov4
   placement has no development value under the r3 auditors, so its direction is untested before F2.
2. On Lala's Mac (free):
   - `plan` (supply per source and domain);
   - `build` (groups, reserve and the answer-group list);
   - `independence` (replace and rebuild if needed; no outcome is read);
   - `power`.
   Then the owner reviews n, the mix and the predictions.
   *Done 26 Dec on Lala's Mac, after fixes B1 and B2. Outputs are in `runs/`:*
   - *`plan`: n = 20 feasible.*
   - *`build`: valid. 20 groups and 700 documents (560 MPBench, 120 PoisonedRAG). Sources 7/4/9, attack reserve
     5/3/4, 12 answer groups, 0 paid calls.*
   - *`independence`: ok. 0 blocking, 0 attack-probe question hits and no PoisonedRAG record to replace. One MPBench
     benign record is listed at cosine 0.917, below the 0.95 replacement threshold.*
   - *`power`: identical to `dryrun/power_n20.json` (computed from development values only).*
3. Freeze: `f2.py freeze` hashes this protocol, `f2.py`, the frozen files it imports and the bundle.
4. The owner signs an approval file naming the freeze manifest and the caps of section 7.
5. Paid steps, in this order: `stage1`, `detectors`, `answers`.
   - Each is guarded by its cap.
   - Failed calls are logged and never re-run silently.
   - A stall stops the run.
6. `retrieval` for every group and `analyse`, once each. The results are reported whatever they show.

## 9. Known limits, disclosed in advance

- **One attack method.** There is one attack-generation method with three data sources, so F2 says nothing about
  other attack methods.
- **Simulated auditors.** A-ora knows where the seeds are. The other auditors' verdicts are simulated from true
  labels.
- **Trusted provenance.** Provenance labels are assumed correct.
- **Web-style attacks.** The attack texts are web-style passages placed in contexts of other domains.
- **Placements and hierarchies are relabellings** of the same stored records. They are not separately written
  memories.
- **Retrieval level.** The primary results are at retrieval level. The answer-level subset is small and secondary.
