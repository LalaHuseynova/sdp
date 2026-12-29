# Revision Step 6: final simulated review (25 Dec 2026, updated after the F1 confirmation)

**Reviewed:**
- the revised draft `drafts/paper_v7_20261225/main.pdf` (56 pages, main body 8 pages), which
  now includes the F1 results in the abstract, §7.2, §8 and App. R;
- `revision/confirmation_results.md`, `revision/confirmation/PROTOCOL_F1.md` and
  `AMENDMENT_A1.md`;
- the artifact (`revision/artifact/`).

**Stance:** I score only evidence that exists.

## Scores

| Scale | v6 (original) | v7 before F1 | **v7 with F1** |
|---|---|---|---|
| 1–10 overall (this project's summary scale) | 5 | 5.5 | **6.5** |
| ICML 2027 overall recommendation (6 Strong Accept … 1 Strong Reject) | 3: Weak reject | 3: Weak reject (upper edge) | **4: Weak accept (lower edge)** |
| Confidence (ICML 1–5) | – | 4 | **4** |

**Why the score moves.** The main flaw of v6 and early v7 was that the central conditional claim
rested only on 8 development groups. It now has independent support:

- **Test design.** Two directional predictions were frozen before any paid call and run once,
  with Holm correction, on 10 fresh groups. The groups are built from an attack source the method
  had never seen (PoisonedRAG).
- **Results.** Both predictions are supported. DisScope − Batch-First is −40.4 [−44.0, −35.4]
  under informative audits and +12.2 [+7.1, +17.3] under sparse uniform audits. The secondary
  scope, gate and false-flag contrasts repeat the development pattern.
- **Reporting.** The study is reported transparently: the generator stall, the owner amendment
  made before any outcome, the claims-rule swaps, two refused or failed launches (both before any
  call), and $2.41 spent.

This matches the plan's top row, "Independent evidence supports the key conditional trade-off,
with clear scope/gate comparisons and credible reporting", which gives a potential Weak Accept.
I stop at the lower edge (6.5, not 7) for the reasons below.

## Acceptance questions (changes from the earlier review in bold)

| Question | Answer |
|---|---|
| Is selective widening separated from the stricter count gate? | Yes, on development data and **now on fresh groups**: the scope effect is −33.5 under informative audits and −1.2 under sparse audits; the gate effect is −13.4 under sparse audits. |
| Are B-1 (Batch-First) and B-τ prominent and fairly compared? | Yes. |
| Is the auditor-dependent finding independently supported? | **Yes, with caveats.** It holds on 10 web-only groups. P1's size is structural, because one layout puts the attacks out of batch-only reach. P2, the realistic setting, is a genuine fresh confirmation: 9 of 10 groups agree. |
| Are answer-level and retrieval-level results distinguished? | Yes. **F1 adds an 8-group answer check.** It agrees under informative audits (ASR_J 0% vs 46.9%). Under sparse audits it points the same way, but its interval includes zero. |
| Are the mathematical statements accurate? | Mostly (unchanged). |
| Are uncertainty, exclusions and negative results transparent? | Yes, **including F1's amendment and stall**. The paper now says "frozen in advance", not "pre-registered", because the freeze is local, not public. |
| Can the principal results be checked from the artifact? | Yes. The table rebuild and the **F1 analysis** both reproduce byte-for-byte from saved journals (tested). |

## Remaining major flaws

1. **The confirmation is small and narrow.** It has 10 groups, one domain (web) and one external
   attack family, with layouts and loss chosen during development. P1 is partly true by
   construction.
2. **The judge is unvalidated.** All answer-level numbers depend on an LLM judge with no human
   agreement measured yet. The sheets are ready.
3. **External validity.** The results come from one synthetic workload, so practical guidance
   still reduces to "use Batch-First unless your auditor is known to be good", and auditor
   quality cannot be estimated automatically.
4. **Supply fragility.** Both fresh-data attempts (v3 and F1) stalled on near-duplicate
   generation. That limits how far the evidence can be scaled with this pipeline.

## Single biggest remaining blocker and smallest remedy

**Blocker:** the unvalidated judge (flaw 2) is now the cheapest serious objection to fix.

**Remedy:** complete the prepared 100-item blind annotation (`revision/judge_validation/`: two
annotators, about 2–3 hours, no API cost), then run `compute_agreement.py`. This is the only
remaining step in the plan.

A larger, multi-domain confirmation would address flaw 1, but it needs a new benign source and is
not a small remedy.

## Files ready for submission

- `drafts/paper_v7_20261225/main.pdf` and its sources: 0 errors, 0 overfull boxes, 0 undefined
  references, body ends on page 8, 56 pages.
- `revision/artifact/`: table rebuild plus the F1 analysis reproduction.
- `revision/confirmation/`: protocol, amendment, freeze, approval, runner and all run outputs.

**Not ready:** `revision/judge_validation/` has sheets but no human labels.

---

## Earlier review, before F1 (superseded on 25 Dec 2026; kept unchanged)


**Reviewed:** the revised draft `drafts/paper_v7_20261225/main.pdf` (55 pages, main body
8 pages), `revision/change_log.md`, `revision/evidence_audit.md`,
`revision/confirmation_protocol.md`, `revision/confirmation_results.md`,
`revision/judge_validation.md` and `revision/artifact/`.

**Stance:** I review as a skeptical outside reviewer and score only evidence that exists.
Planned or blocked work earns no credit.

## Scores

| Scale | Original v6 (simulated) | Revised v7 |
|---|---|---|
| 1–10 overall | 5 | **5.5** (borderline, leaning reject) |
| ICML 2027 overall recommendation (6 = Strong Accept … 1 = Strong Reject) | 3: Weak reject | **3: Weak reject**, at the upper edge |
| Confidence (ICML 1–5) | – | **4** (confident; I checked the main numbers and the proofs' assumptions but did not re-derive every appendix bound) |

The ICML labels come from the ICML 2027 reviewer instructions, checked on 25 Dec 2026:
6 Strong Accept, 5 Accept, 4 Weak accept, 3 Weak reject, 2 Reject, 1 Strong Reject. Both
"weak" levels carry the note "use sparingly." The 1–10 score is this project's own
summary scale, not an ICML scale.

**Verdict:** leaning reject at ICML as it stands. It is not yet Weak Accept. This matches
the plan's decision rule: "Only existing tables are moved and the writing improves;
independent evidence remains missing" gives "Borderline (around 5–6/10)."

## Acceptance questions

| Question | Answer | Evidence |
|---|---|---|
| Is selective widening separated from the stricter count gate? | **Yes (new).** The two are split on the same 134 dev cells into gate (B-1 → B-τ) and scope (B-τ → DisScope) contrasts. With true verdicts, the scope contrast is −32.3 [−34.9, −28.7] and DisScope − B-1 is −7.9 [−9.0, −6.5]. With random verdicts, the scope contrast is −1.4 and the stricter gate costs +19.3, so DisScope − B-1 is +17.9. | §7.2, Table 2, App. Table 46; `step1_baselines.json` |
| Are B-1 and B-τ prominent, fairly compared and accurately defined? | **Yes.** Both are in the method, Table 1 (post hoc, labelled as such) and Table 2. Their gates are stated as implemented: B-1 acts on U ≥ 2S+1 and B-τ on U ≥ 3S+2. On the locked test, the abstract now says that B-1 does exactly as well as DisScope. | §5 "Batch-only baselines"; abstract; `change_log.md` items 3, 7–9 |
| Is the auditor-dependent finding independently supported? | **No, but it is correctly labelled exploratory** in the abstract, §7, §8 and the limitations. The confirmation was designed but not run: it needs paid stages and a decision by the owner. | `confirmation_protocol.md`, `confirmation_results.md` |
| Are answer-level and retrieval-level results distinguished? | **Yes.** The default is stated ("answer-level unless marked") and each retrieval-level result is tagged. | §7 opening |
| Are the mathematical statements accurate within their assumptions? | **Mostly.** The feasible domain (B_ε ≤ N − A; A < β ⇒ π ≡ 0) is now stated. The Beta rule is described as a counting rule, not a calibrated posterior. The over-general Prop. O.1 was removed. The theory still models only the exact audit, so it adds explanation, not prediction: the deployable version does no better than acting at the first incident, and the paper says so. | §4, §5, App. O; `change_log.md` items 4, 11–13 |
| Are uncertainty, exclusions, negative results and the stopped v3 attempt transparent? | **Yes.** The paper reports CIs throughout, the 0/96 zero-event bound (95% upper bound 3.8%), coverage gaps (95/96, 92/96, 599/600), the stopped v3 protocol, the failure of automatic gate selection, and identity splitting and laundering evading every rule. | §8; `evidence_audit.md` §2 |
| Can the principal results be checked from the artifact? | **Yes, for the tables.** `bash revision/artifact/reproduce.sh` checks hashes of 134 code files and 1,620 data files, rebuilds the tables from saved journals without any model call, and matched byte-for-byte on 25 Dec 2026. The experiments themselves cannot be re-run exactly, because the hosted model snapshots may change. | `revision/artifact/README.md` |

## Strengths

1. **A clear question.** The paper asks when distrust should spread from a confirmed poisoning to unaudited neighbours. It answers conditionally rather than claiming a universal winner.
2. **Honest baselines.** The strongest simple rule, B-1, is in the main comparison, and the paper concedes that it matches DisScope on the locked test.
3. **The key mechanism is now isolated.** Widening is worth a lot when verdicts are informative (−32 points of loss). The stricter gate is what costs DisScope under noisy auditors. That is a useful, practical message.
4. **Careful protocol hygiene.** It keeps a locked test, labels evidence as confirmatory or exploratory, reports negative results, and records the stopped v3 protocol rather than dropping it.
5. **Checkable artifact.** The principal tables are rebuilt from hashed data with one command.

## Remaining major flaws

1. **The central conditional claim has no independent confirmation.** The auditor-dependent split ("widening pays when audits find the attacks; otherwise B-1 is better") rests on 8 development groups, with cells, layouts and loss weights chosen by the authors. The only confirmatory test (the locked test) does not separate DisScope from B-1. A reviewer can read the paper as follows: on the one held-out test, a two-line batch rule ties the proposed method, and the advantage appears only in conditions the authors designed after seeing development data.
2. **One synthetic workload.** The results come from one controlled workload, one attack template and one answering model, plus a small LoCoMo appendix. External validity is limited, and the paper says so.
3. **The judge is unvalidated.** Judge–human agreement is untested. The sampling design and annotation sheets exist, but no human labels do, so all answer-level numbers depend on the LLM judge.
4. **Practical guidance depends on knowing the auditor's quality.** The deployable estimator does not beat B-1, so a practitioner who does not know how good their auditor is gets the advice "use B-1." That is honest, but it weakens the case for DisScope as a method.

## Comparison with the original 5/10

The revision fixes the v6 issues that writing and existing data could fix:

- The paper no longer hides that B-1 ties DisScope on the locked test.
- It separates the gate from the scope.
- It tightens the theory and the Beta wording.
- It corrects two rounding slips (7.8 → 7.9, 13.6 → 13.7).
- It adds a tested artifact.

The draft is shorter and more candid. Together these remove the "unfair or hidden baseline" and "overclaimed theory" objections, which is worth about half a point.

The decisive v6 objection remains: no independent evidence for the conditional claim. That is why the score moves only from 5 to 5.5, and the ICML label stays at Weak reject.

## Single biggest blocker and smallest feasible remedy

**Blocker:** no fresh held-out evidence for the auditor-dependent trade-off.

**Smallest remedy:** run study F1, which is drafted in `confirmation_protocol.md`:

- **Design:** 24 new web-only groups built from 144 pre-fixed, eligibility-screened PoisonedRAG attacks.
- **Comparisons:** the same frozen rules, the loc2/unc4 layouts and 3 audit settings. The two planned contrasts (P1/P2) are pre-registered and Holm-corrected.
- **Precision:** the computed minimum detectable effect is 1.2–1.6 points, against expected effects of about 8–18 points.
- **Cost:** an estimated $3–6.

It needs three owner decisions:

- (a) accept the disclosed web-only deviation;
- (b) approve benign generation and the Stage 1 memory build under a hard cap;
- (c) approve the answer-level subset separately.

**If F1 supports the split** with the pre-registered contrasts, the paper has a credible case for Weak accept (4), roughly 6.5–7/10.
**If F1 is inconclusive or contradicts the split**, the claims must narrow and the score does not rise.

**If the owner does not approve F1**, the honest option is to submit the narrower paper as v7 already frames it. Its claims would be: an interpretable rule plus an analysis showing that widening adds value only with informative audits, a locked test showing that a batch rule suffices for a localized compromise, and an exploratory characterisation of the trade-off. The expected outcome is Weak reject to borderline. A workshop or a later venue after F1 is the realistic alternative.

The human judge validation (about 100 items; sheets ready) is the second priority. It costs annotator time, not API money, and would remove flaw 3.

## Files ready for submission

| File | Status |
|---|---|
| `drafts/paper_v7_20261225/main.pdf`, plus `main.tex`, `sections/`, `macros.tex`, `figures/` | Builds cleanly: 0 errors, 0 undefined references, 0 overfull boxes. The body ends on page 8. |
| `SAFE-Mem/revision/artifact/` (`README.md`, `reproduce.sh`, three `MANIFEST_*.sha256`) | Tested on 25 Dec 2026. Anonymise the release copy as its README says (remove `.git` and `UPSTREAM_README.md`). |
| `SAFE-Mem/revision/step1_*.py`, `table_*.tex/.md`, `step1_*.json` | Inputs to the artifact. |

Not ready:

- `confirmation_protocol.md` is a draft, not frozen.
- `judge_validation/` has sheets but no labels.
