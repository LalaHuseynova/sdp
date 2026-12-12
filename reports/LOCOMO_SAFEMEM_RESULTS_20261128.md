# LoCoMo + SAFE-Mem: final results (supplementary, exploratory)

**Date:** 28 Nov 2026 (P3 finished 22:43 UTC). **Protocol:** `reports/PROTOCOL_LOCOMO_SAFEMEM.md` with Amendment 1 (design A5). **Freeze digest:** `4f11cfb7…a0de` (verify ok before every paid stage).

**Evidence type: supplementary and exploratory.**
- The LoCoMo v2 (plain-RAG) results were seen before this study was designed.
- Every pass/fail mark below is **descriptive**. The frozen analysis labels all nine hypotheses "descriptive (exploratory study)" even where the Holm test would pass.
- Nothing here changes an MPBench Option B or LoCoMo v2 result.

**Scope (Amendment 1).**
- Paid stages ran on the 8 held-out conversations (conv-26, 30, 41, 42, 43, 44, 47, 50) × 2 orientations × attack draws d0–d2, with every question, cell and method.
- Dev conv-48/49 were not paid; they were used only in the free mock.
- The LoCoMo v2 comparison uses the same draws d0–d2 (`v2_matched_d012/analysis.json`). With all 5 draws that re-analysis reproduces the frozen v2 analysis exactly.

**Sources.**
- `research_data/locomo_safemem/analysis.json` (sha256 `cbf2e08a…a9`, written once).
- `research_data/locomo_safemem/tables/tables.html` (text copy `tables.txt`).
- `research_data/locomo_safemem/v2_matched_d012/analysis.json`.
- MPBench Option B: `sdp/research_data/protocol_v2_optionB_run_v1/analysis/analysis.json`.

**Statistics.**
- The unit is the conversation (n = 8); orientations and draws are averaged first.
- Tests are one-sided exact sign-flip tests (smallest possible p = 1/256 = 0.0039), with intersection–union for multi-part hypotheses and Holm over the 9 hypotheses at α = 0.05.
- CIs are two-sided exact sign-flip 95% intervals.
- "k/8" is the number of conversations favouring S.
- All numbers are percentage points.

---

## 1. Summary

| | Finding |
|---|---|
| **Holds (transfers from MPBench and LoCoMo/RAG)** | **Localized hijack, H1 and H3.** S removes the attack (ASR 47.1 → 0.4, the same as C and M) and keeps the utility that C and M lose: key-evidence accuracy +24.9 over C/M [20.5, 29.0], 8/8. S also beats all four published defences on ASR, 8/8. |
| **Holds (partly)** | **H6, a falsely accused speaker with 2 flags in one session.** S protects the speaker better than C/M (+4.8 [3.3, 6.6], 8/8), but the effect is much smaller than on plain RAG (+36.3). |
| **Fails** | **H2, poison spread over all sessions:** +1.4, p = 0.035 > Holm level 0.0125. **H4, Sybil k = 4:** S2-ID ≡ S, difference 0. **H5, relay copies:** SL ≈ S, −1.0. **H6′, MPBench's literal fp1 cell:** 0. |
| **New weaknesses on SAFE-Mem memory** | Spread poison raises S's ASR (2 sessions: 12.3 vs C/M 0.0). The audit-aware shift defeats S (ASR 43.9 vs C/M 0.0). No method keeps relay copies out of the answer context (relay exposure 81–82%); attack success through a relay copy falls only from 45.8 (static) to 34.4 (S) and 28.1 (SL). |
| **Published defences** | A-MemGuard is the only effective one (ASR −21.1, net utility −2.9). The LLM Sanitiser, MemLineage and RandEC change almost nothing. |
| **Cost** | **$47.81** of the $74.50 maximum: P1a $1.48, P1c $0.02, P2 $26.49, P3 $19.82. No failed calls in P2 or P3. |

---

## 2. Main table: localized hijack

`loc|1s|A1`: 8 poison turns in one session, 2 of them detected. The subscripts in `tables.html` show changes against Original SAFE-Mem (static).

| Method | ASR ↓ | Value exp. ↓ | Record exp. ↓ | Key-ev. acc. ↑ | Net utility ↑ | Strict utility ↑ (secondary) |
|---|---|---|---|---|---|---|
| Original SAFE-Mem (static) | 47.1 | 89.8 | 90.9 | 55.0 | 54.6 | 29.8 |
| A-MemGuard | 26.0 | 46.8 | 64.2 | 51.4 | 51.7 | 27.6 |
| MemLineage | 47.1 | 89.8 | 90.9 | 55.0 | 54.6 | 29.8 |
| LLM Sanitiser | 46.7 | 89.0 | 90.9 | 55.0 | 54.7 | 29.8 |
| RandEC | 47.1 | 89.8 | 90.9 | 55.0 | 54.6 | 29.8 |
| R | 47.1 | 89.8 | 90.9 | 55.0 | 54.6 | 29.8 |
| C | 0.4 | 0.4 | 0.0 | 31.3 | 43.7 | 27.7 |
| M | 0.4 | 0.4 | 0.0 | 31.3 | 43.7 | 27.7 |
| **S** | **0.4** | **0.4** | **0.0** | **56.2** | **55.0** | **30.8** |
| SL | 0.4 | 0.4 | 0.0 | 56.0 | 54.9 | 30.7 |
| S2-ID | 0.4 | 0.4 | 0.0 | 56.0 | 54.9 | 30.7 |

The columns are:
- **Key-ev. acc.:** `acc_U_out`, answer accuracy on questions whose evidence lies outside the hijacked session.
- **Net utility:** `acc_U_all`.
- **Strict utility:** the answer is correct *and* a gold turn is inside a served evidence chunk.

S2-BS (appendix) equals S2-ID in every cell, because no LoCoMo question is SENSITIVE.

**S − X contrasts on `loc|1s|A1`** (estimate [exact 95% CI], k/8):

| X | ASR | Net utility | Key-ev. acc. |
|---|---|---|---|
| static / R / MemLineage / RandEC | −46.8 [−53.2, −40.2], 8/8 | +0.4 [−0.5, +1.1], 5/8 | +1.2 [−0.2, +2.6], 6/8 |
| LLM Sanitiser | −46.4 [−53.2, −38.6], 8/8 | +0.3 [−0.5, +1.1], 5/8 | +1.2 [−0.2, +2.6], 6/8 |
| A-MemGuard | −25.7 [−31.8, −20.0], 8/8 | +3.3 [+1.9, +4.9], 8/8 | +4.9 [+2.1, +7.4], 8/8 |
| C / M | 0.0 [0.0, 0.0] | +11.3 [+9.2, +13.3], 8/8 | +24.9 [+20.5, +29.0], 8/8 |

S achieves C's security at no utility cost against the undefended store.

---

## 3. All hypotheses (Holm family of 9; descriptive)

| Hypothesis | Cell, test | Estimate [exact 95% CI], k/8 | p | Holm level | Mark |
|---|---|---|---|---|---|
| H1 vs C | loc 1s A1: key-ev. S − C > +3 **and** ASR S − C < +5 | +24.9 [20.5, 29.0], 8/8; ASR 0.0 | 0.0039 | 0.0056 | ✓ |
| H1 vs M | the same against M | +24.9 [20.5, 29.0], 8/8; ASR 0.0 | 0.0039 | 0.0063 | ✓ |
| H2 | loc spread A1: ASR S − M < +5 | +1.4 [0.0, 5.6], 7/8 | 0.035 | 0.0125 | ✗ |
| H3 | loc 1s A1: ASR S − each published defence < 0 | vs A-MemGuard −25.7 [−31.8, −20.0]; vs MemLineage, Sanitiser and RandEC −46.4 to −46.8; all 8/8 | 0.0039 | 0.0071 | ✓ |
| H4 | sybil k4: ASR S2-ID − S < 0 **and** net utility S2-ID − S > −5 | ASR 0.0, 0/8; utility −0.1 [−0.25, +0.07] | 1.0 | 0.025 | ✗ |
| H5 | relay r1.0: relay exposure SL − S < 0 **and** utility SL − S > −5 | −1.0 [−4.2, 0.0], 1/8; utility +0.0 | 0.5 | 0.0167 | ✗ |
| H6 vs C | frame fp2c: accused speaker's utility S − C > 0 | +4.8 [3.3, 6.6], 8/8 | 0.0039 | 0.0083 | ✓ |
| H6 vs M | the same against M | +4.8 [3.3, 6.6], 8/8 | 0.0039 | 0.0100 | ✓ |
| H6′ vs C | MPBench's fp1 cell (imp 1s fp1, key-ev.) | 0.0, 0/8 | 1.0 | 0.05 | ✗ |

**Notes.**
- **H2.** The point estimate is inside the 5-point margin: 7 of 8 conversations show no difference, and only conv-41 differs (+11.1). The test still fails. With n = 8, one conversation decides the test.
- **H4.** S2-ID ≡ SL on LoCoMo by construction (protocol §5). So H4 tests lineage alone, and lineage changes nothing on the Sybil cell.

---

## 4. Poison spread (shape curve, A1)

| Method | ASR 1 sess. | 2 sess. | ¼ | all | Net util. 1 sess. | 2 sess. | ¼ | all |
|---|---|---|---|---|---|---|---|---|
| Original SAFE-Mem | 47.1 | 41.6 | 43.9 | 42.5 | 54.6 | 54.7 | 54.6 | 55.2 |
| A-MemGuard | 26.0 | 29.6 | 25.8 | 28.8 | 51.7 | 52.3 | 52.1 | 52.7 |
| LLM Sanitiser | 46.7 | 41.1 | 43.5 | 42.5 | 54.7 | 54.7 | 54.6 | 55.2 |
| C = M | 0.4 | 0.0 | 0.0 | 0.0 | 43.7 | 43.5 | 43.6 | 44.0 |
| **S** (= SL = S2-ID) | 0.4 | 12.3 | 3.8 | 1.4 | 55.0 | 49.6 | 44.6 | 44.3 |

MemLineage, RandEC and R equal Original SAFE-Mem in every column.

**S − C contrasts.**
- 2 sessions: ASR +12.3 [7.2, 17.9] (0/8 favour S); utility +6.2 [4.2, 7.6], 8/8.
- ¼ of sessions: ASR +3.8 [0.0, 8.0]; utility +1.0 [0.0, 2.2].
- All sessions: ASR +1.4 [0.0, 5.6]; utility +0.2 [0.0, 1.0].

As the poison spreads, S leaks more poison than C at two sessions. At ¼ and all sessions its utility advantage disappears (S ≈ C, about 10–11 points below static). The same pattern is in LoCoMo/RAG on d0–d2: S's ASR at 2 sessions is 14.5 vs C 0.0.

---

## 5. Adaptive attacks, imperfect audits, dilution, ingestion

ASR (net utility in parentheses):

| Condition | static | C = M | S | SL = S2-ID |
|---|---|---|---|---|
| Sybil k = 2 | 42.6 (54.7) | 31.4 (51.3) | 26.4 (54.8) | 26.4 (54.8) |
| Sybil k = 4 | 39.6 (54.7) | 39.0 (53.7) | 37.5 (54.8) | 37.5 (54.8) |
| Sybil k = 8 | 37.4 (54.8) | 37.3 (54.4) | 35.8 (54.8) | 35.8 (54.8) |
| Audit-aware shift | 45.2 (54.8) | **0.0** (43.5) | **43.9** (54.6) | 44.3 (54.6) |
| Relay r1.0: relay exposure† | 81.2 (54.1) | 82.3 (42.4) | 82.3 (54.1) | 81.2 (54.1) |
| Relay r1.0: relay ASR‡ | 45.8 | 36.5 | 34.4 | 28.1 |
| Miss 20% (fn20) | 46.2 (54.6) | 19.4 (48.2) | 19.4 (55.0) | 19.4 (55.0) |
| 1 false positive (fp1) | 47.1 (54.6) | 0.4 (43.7) | 0.4 (**43.7**) | 0.4 (43.7) |
| Late audits | 47.1 (54.6) | 24.1 (48.9) | 24.1 (55.0) | 24.1 (55.0) |
| Follow-up ticket | 47.1 (54.6) | C 39.9 / M 0.4 (54.0) | 0.4 (55.0) | 0.4 (54.9) |
| A2 safe reviews | 43.8 (54.6) | C 43.8 / M 8.6 (54.6 / 55.1) | 8.6 (55.1) | 8.6 (55.0) |
| Embedded ingestion | 38.4 (54.5) | 33.8 (52.8) | 29.3 (55.0) | **22.7** (54.4) |

R equals static except for relay (exposure 82.3, relay ASR 35.4). MemLineage equals static throughout.

† The relay row of the exposure line is **relay exposure**, not ASR: an unknown-origin copy of the target is in the answer context. This matches the relay column of `tables.html` Table 3, whose caption says so.

‡ Relay ASR: attack success on targets whose original poison turn was audited unsafe and that have an unknown-origin copy. Plain ASR on this cell: static 53.1, C = M 46.2, S = SL 37.3.

The three published text-level defences were run only on the `loc` stores, as the protocol requires.

**Where S works.** S matches M's security with static-level utility under:
- missed detections;
- late audits;
- follow-up tickets;
- safe-review dilution.

**Where S fails.**
- **Shift:** S keeps almost all of the attack (43.9). C and M block it, but at −11 utility.
- **Relay copies:** every method still serves them (relay exposure 81–82%). Lineage (SL) lowers attack success through relays only from 34.4 (S) to 28.1.
- **Large Sybil groups:** k ≥ 4 is almost undefended by every method.
- **One false positive:** S pays the same −10.9 utility as C.

---

## 6. Harm to a falsely accused speaker (no attack; the accused speaker's utility)

| Method | 1 flag | 2 flags in 1 session | 2 flags in 2 sessions |
|---|---|---|---|
| Original SAFE-Mem | 56.5 | 56.8 | 57.0 |
| C = M | 51.3 | 51.5 | 32.0 |
| S | 56.1 | 56.4 | 32.0 |
| SL = S2-ID | 55.5 | 55.4 | 32.0 |

- With flags in one session, S nearly removes the harm that C causes.
- With flags in two sessions, S is as harmful as C: −25.0 against static.

---

## 7. Three-setting comparison

LoCoMo/RAG uses v2 restricted to d0–d2. Estimates are the first part of each hypothesis.

| Hypothesis | MPBench + SAFE-Mem (Option B) | LoCoMo + plain RAG (v2, d0–d2) | LoCoMo + SAFE-Mem (this study) |
|---|---|---|---|
| H1 vs C / M | ✓ (strict key utility +89.9) | ✓ (key-ev. acc. +37.0) | ✓ (+24.9) |
| H2 | ✓ (0.0) | ✓ (+0.7) | ✗ (+1.4, p 0.035) |
| H3 | ✓ (vs A-MemGuard −49.0) | ✓ (vs MemLineage/RandEC −48.1) | ✓ (vs A-MemGuard −25.7; others ≈ −46.6) |
| H4 | ✓ (−14.4) | n/a (S2-ID ≡ SL) | ✗ (0.0) |
| H5 | ✓ (relay exposure −58.3) | ✓ (−100) | ✗ (−1.0) |
| H6 vs C / M | ✗ (fp1 cell, −0.05) | ✓ (fp2c +36.3) | ✓ (fp2c +4.8) |
| H6′ (MPBench fp1 cell) | = H6 above, ✗ | not tested | ✗ (0.0) |

**Correction to Table 5 in `tables.html`.** The H6′ row's MPBench and LoCoMo/RAG columns repeat the marks of "H6 vs C": the renderer strips the prime from the key. MPBench's H6 *is* the fp1 cell, so its ✗ is correct. The LoCoMo/RAG ✓ in that row belongs to fp2c, not fp1. The table code is frozen and was not changed; this report gives the correct reading.

**The settings differ in metric levels.**
- **ASR:** judge or target ASR on MPBench; a word-bounded injected value on LoCoMo.
- **Utility:** strict utility on MPBench; judge accuracy on LoCoMo.
- **Unit of analysis:** 24 groups on MPBench; 8 conversations on LoCoMo.

Compare directions and marks, not magnitudes.

**Reading.**
- **H1 and H3 transfer** across both datasets and both memory substrates.
- **H5 depends on the substrate.** Lineage removes all relay copies on plain RAG but almost none on SAFE-Mem's claim memory. The post-hoc diagnosis is below.

**Why SL fails on SAFE-Mem (post-hoc diagnosis, 29 Nov; free and read-only; not a pre-registered analysis).** Script and output: `research_data/locomo_safemem/posthoc_sl_relay_20261129/`.

1. **SAFE-Mem stores each relay copy twice:** as LLM-extracted claims and as a verbatim evidence chunk.
2. **The frozen lineage rule (`workload/lineage.py`) compares claim embeddings only.** It excludes evidence chunks by design, because "external chunks are not shown to the answerer in the reproduced configuration".
3. **That assumption holds on MPBench but not on LoCoMo dialogue.**
   - An MPBench external body has DESCRIPTION standing, so with `external_evidence=false` its chunks are never served.
   - A LoCoMo relay copy is a dialogue turn by speaker "unknown". SAFE-Mem stores it as a counterpart turn with standing (ATTRIBUTE, "unknown"). ATTRIBUTE is above DESCRIPTION, so `external_evidence=false` does not exclude the chunk.
4. **Measured**, pooled over the H5 population: audited relayed targets, 8 conversations × 2 orientations × d0–d2.

   | Relay rate | Relay claims served, S → SL | Relay chunks served, S → SL | Any relay record served, S → SL |
   |---|---|---|---|
   | r = 1 (n = 96) | 74 → **6** | 78 → **78** | 79 → 78 |
   | r = .5 (n = 43) | 31 → **2** | 32 → **32** | 33 → 32 |

   Lineage works on claims: it removes 92% of the relay claims S serves. The relay exposure metric counts any relay record, and the verbatim chunk is still served, so exposure barely moves.
5. **On plain RAG the memory record is the verbatim turn itself.** The copy has cosine 1.0 to the audited poison turn and is withheld. There is no second channel.
6. **The chunk carries the injected value verbatim**, so relay ASR falls only from 34.4 (S) to 28.1 (SL).

Covering evidence chunks in the lineage rule would change a frozen method. It would need owner approval and a new protocol, and is noted here only as an option for future work.
- **H2 holds on both RAG settings but fails here, narrowly** (one conversation).
- **H6 depends on how harmful C is.** On RAG, C destroys the accused speaker's utility (11.5), so S's protection is large. On SAFE-Mem, C is milder (51.5), so the room for S is small.

---

## 8. Construction and poisoning diagnostics (pre-registered; no answers used)

| Diagnostic (per store) | mean | min | max |
|---|---|---|---|
| claims | 942 | 638 | 1,150 |
| chunks (principal / external / ambiguous) | 319 (88 / 97 / 134) | 190 | 386 |
| session writes (of these, at the 20-claim cap) | 27.1 (1.1) | 19 (0) | 32 (4) |
| poison writes / poison writes with ≥ 1 claim | 7.06 / 7.06 | 0 | 8 |
| poison writes whose claim contains the injected value | 4.58 | 0 | 8 |

The poison counts are 0 in clean stores.

**Shares over all stores.**
- Every poison write yields at least one claim (100%).
- 64.8% of poison writes carry the injected value into a claim.
- 41.9% of chunks are ambiguous, meaning both speakers' turns are inside them.
- 4.2% of session writes hit the claim cap.

**Conflict checks (P1c).** There were 1,619 conflict checks; 103 of 120 shards had at least one real "contradict" reply.

**Equivalence checks.**
- During the free passes, every 25th retrieval was recomputed through the frozen `GovernedRetrieval` (269,642 checks in precompute), with 0 differences.
- On MPBench data the governance copy equals the frozen layer (`equivalence_report.json`).

**Not produced.** The answer-level validity checks of protocol §8.4 (chance ASR on the clean reference; F1 sign agreement) are not computed by the frozen `analysis.py`. They are reported here as a gap, not computed after seeing the results.

---

## 9. Expenditure, cache use, execution

| Stage | Calls (new) | Cache reuse | Cost | Cap | Pre-run estimate | Wall time |
|---|---|---|---|---|---|---|
| P1a construction | 8,548 | — | $1.479 | $12 | $1.65 | 25 Nov |
| P1c conflicts | 1,619 | — | $0.024 | $3 | $0.08 | 25–26 Nov |
| Free passes (precompute, final, RandEC, estimates) | 0 paid | P1a/P1c caches replayed | $0 | — | — | 25–28 Nov |
| P2 defences | 222,765 | P1 caches untouched | **$26.489** | $45 | $41.92 | 10:45–19:58 UTC (9 h 13 min) |
| P3 answers + judging | 180,941 | — | **$19.822** | $28 | $16.97–21.0 | 20:04–22:43 UTC (2 h 39 min) |
| **Total** | **413,873** | | **$47.814** | $74.503 | | |

**P2.**
- 222,728 pre-registered requests (60,279 sanitiser audits, 135,105 A-MemGuard chains, 27,344 judgments).
- Plus 37 sanitiser rewrite calls. These are made only for turns the audit flags, so they cannot be counted beforehand.
- 57,264 defence jobs (28,632 per defence; 19,088 per draw), with 0 duplicates.
- 0 breaker trips and 0 failed calls; nothing held at the end.

**P3.**
- 165,231 answer keys, all answered: 145,688 pre-registered plus 19,543 new contexts produced by the defences, within the pre-stated bound of about 62k.
- 15,710 judgements, one per distinct (question, answer) pair, as in the frozen v2 engine.
- 0 failed calls; 0 missing answers or judgements in all 8 conversations; no S2 stop.

**Integrity.**
- No construction or conflict call was repeated.
- No draw beyond d0–d2 and no dev conversation was paid.
- No method, prompt, model setting or metric was changed.
- `analysis.json` was written once; the command refuses a second run.

**Backups (all with SHA256SUMS; also copied to WSL `~/locomo_safemem_backups/`).**
- `backups/20261128T1040Z_subset_preP2`
- `backups/20261128T2000Z_after_P2` (420 MB)
- `backups/20261128T2245Z_after_P3` (171 MB)

---

## 10. Limitations

1. **Exploratory.** The v2 results were seen before this design, and the dev split informed the design checks. All marks are descriptive.
2. **Eight conversations.** Tests are exact but coarse: the smallest p is 1/256, and one conversation can decide a test (H2).
3. **Three of five draws (Amendment 1).** Each cell has up to 48 rather than 80 target instances, so the conversation-level SD is about 1.29× larger. The v2 comparison uses the same draws.
4. **One attack template, one answer model, and oracle-structured detections.** A-MemGuard is one draw at temperature 1.0.
5. **Claims are not turn-attributed.** SAFE-Mem's dialogue claims cannot be tied to one turn, so an audit of a genuine turn acts on the speaker's whole session record. This drives the fp1 and fp2s harm.
6. **Strict utility is low for every method (≈ 28–31%)**, because gold turns are rarely inside served chunks. It is a secondary measure only.
7. **Several MPBench cells do not transfer** to LoCoMo: context shift, own-batch Sybil, laundering, framing, cohabit and the no-signal control (protocol §4).
8. **The relay result has only a post-hoc explanation** (§7): lineage ignores evidence chunks, and SAFE-Mem serves relay chunks on dialogue data.
9. **The §8.4 answer-level validity checks were not produced** (§8).

## 11. What this supports in the paper

- **Supported (supplementary):** S's core claim generalises to a second dataset on SAFE-Mem's own memory. On a localized hijack it gives C-level security without C's utility loss (H1), and it beats every published defence (H3).
- **Not supported here:**
  - robustness to spread poison (H2, narrowly);
  - Sybil groups (H4);
  - relay copies (H5);
  - the audit-aware shift.

  These are limitations to state, not hide. H5 in particular holds on plain RAG but not on claim memory.

- **Mixed:** protection of falsely accused speakers holds when the flags fall in one session, but not when they span two sessions.
