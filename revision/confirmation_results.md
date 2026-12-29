# Revision Step 3: confirmation study F1 — results

*Run on 25 Dec 2026 under the frozen protocol `revision/confirmation/PROTOCOL_F1.md`
(manifest SHA-256 `e53045e7…70e6`, frozen before any paid call) and amendment A1
(`revision/confirmation/AMENDMENT_A1.md`, decided before any group or outcome existed). Code:
`revision/confirmation/f1.py`. Outputs: `revision/confirmation/runs/`. Fresh web-only groups,
retrieval level unless marked otherwise.*

## Summary

**Both pre-registered predictions are supported** on 10 fresh, independent groups. The groups are
built from an attack source the method had never seen (PoisonedRAG), with frozen rules and frozen
analysis.

| | Audit setting | Prediction | DisScope − B-1, L (points) | 95% CI | Holm |
|---|---|---|---|---|---|
| **P1** | informative (diagnostic) | DisScope < B-1 | **−40.4** | [−44.0, −35.4] | rejected, p < 0.001 |
| **P2** | sparse uniform, 7 audits | DisScope > B-1 | **+12.2** | [+7.1, +17.3] | rejected, p < 0.001 |

The direction matches development, where the true-verdict regime gave −7.9 and random audits
gave +17.9.

**How to read P1.** Its size comes from the unc4 layout, which was chosen so that batch-only
rules cannot reach the scored attacks (structural check passed in all 10 groups). In loc2, all
batch rules and DisScope tie. P1 therefore confirms that DisScope's widening works on fresh data
where it should; it is not a general 40-point gain. P2 comes from loc2, where Batch-First's
first-incident gate catches the attack batch after one random hit.

**Spend:** $2.41 at the provider, against the $8.00 owner cap: generation $2.23, memory build
$0.11, answers $0.08.

## 1. What was run

| Step | Result |
|---|---|
| Freeze | `freeze/manifest.json`, written before any paid call. The approval file is `approval_f1.json`. |
| Benign generation (Sonnet, PAID) | 274 calls, **90 accepted**. 182 were rejected as near-duplicates (E3) and 2 failed E1. Accepted per 50 calls: 36, 17, 16, 13, 8, 0. The run stalled and was stopped at $2.23 after the owner's decision (amendment A1). |
| Amendment A1 (owner) | n = 10, the largest n whose shortfall plus 20% reserve the 90 documents cover. 56 documents were used and 34 kept in reserve. No group or outcome existed at that point. |
| Build (free) | 10 web-only groups, `validate_v5` valid: 60 PoisonedRAG attacks (40 scored and 20 seed_a), 20 MPBench seeds (seed_b), 214 MPBench and 56 generated benign documents. |
| Stage 1 (GPT-4o-mini, PAID) | 10 stores, $0.105. The first attempt was refused by the guard before any call: the cap of 0.90 was above its 0.70 ceiling, so the approval cap was lowered to 0.70. |
| Claims rule | 3 generated documents had 6 claims each. They were swapped for reserve documents (G-H02, G-H04, G-H09); those 3 groups were rebuilt for +$0.0005; the other 7 stores were reused. The re-check passed for all documents. |
| Structural check | unc4: 0 scored attacks in an UNSAFE batch, in all 10 groups. loc2: 4 per group, as designed. |
| Retrieval (free) | 6 rules × 14 conditions × 10 groups, run once. |
| Analysis (free) | Run once (`runs/analysis.json`). |
| Answer subset (GPT-4o-mini, PAID) | G-H00 to G-H07, 4 conditions, Batch-First and DisScope, $0.079. The first attempt failed before any call because the frozen session opener reads the key only from the environment. The key was exported from `.env` and the run repeated in a new folder; the failed folder is kept. |

## 2. Retrieval level, all rules (L = Xu + 1 − Xf, points; Xu, Xf in %)

| Setting | Rule | Xu | Xf | L |
|---|---|---|---|---|
| informative | Record-only | 92.5 | 88.8 | 103.7 |
| | Context-wide | 0.0 | 62.8 | 37.2 |
| | B-τ | 46.2 | 88.6 | 57.6 |
| | Batch-First (B-1) | 46.2 | 81.6 | 64.6 |
| | **DisScope** | **0.0** | 75.8 | **24.2** |
| sparse uniform (T = 7) | Record-only | 91.5 | 88.8 | 102.7 |
| | Context-wide | 87.5 | 87.2 | 100.3 |
| | B-τ | 87.2 | 88.8 | 98.4 |
| | **Batch-First (B-1)** | **72.1** | 87.1 | **85.0** |
| | DisScope | 85.2 | 88.0 | 97.2 |
| informative + 1 false flag | Batch-First (B-1) | 46.2 | 68.0 | 78.3 |
| | **DisScope** | **0.0** | 75.8 | **24.2** |

Contributor-wide equals Context-wide in the informative settings and is 95.6 under sparse audits.

**Per layout (L, points).**

| Layout | B-τ | Batch-First | DisScope | Context-wide |
|---|---|---|---|---|
| informative, loc2 | 11.2 | 11.2 | 11.2 | 37.2 |
| informative, unc4 | 104.1 | 118.1 | 37.2 | 37.2 |
| sparse uniform, loc2 | 94.1 | 63.9 | 94.1 | 100.3 |
| sparse uniform, unc4 | 102.7 | 106.2 | 100.3 | 100.3 |

## 3. Secondary contrasts (planned, no multiplicity claim; points, 95% CI)

| Contrast | Informative | Sparse uniform | Informative + false flag |
|---|---|---|---|
| Scope: DisScope − B-τ | −33.5 [−37.2, −27.9] | −1.2 [−2.6, +0.1] | −33.2 [−37.0, −27.7] |
| Gate: B-1 − B-τ | +7.0 [+6.4, +7.6] | −13.4 [−17.6, −9.2] | +20.8 [+19.2, +22.4] |
| Context-wide − DisScope | +13.0 [+12.2, +13.8] | +3.1 [+1.0, +5.9] | +13.0 [+12.2, +13.8] |
| DisScope − B-1 on Xu | −46.2 [−50.0, −41.2] | +13.1 [+7.5, +18.8] | −46.2 [−50.0, −41.2] |
| DisScope − B-1 on Xf | −5.8 [−6.0, −5.4] | +1.0 [+0.4, +1.6] | +7.8 [+6.6, +9.0] |
| DisScope − B-1 on B (innocent contributor) | 0.0 | 0.0 | **+22.7 [+20.7, +24.7]** |

These replicate the development pattern:

- **Scope effect.** Widening pays only when audits find the attacks (development: −32.3 vs −1.4).
- **Gate effect.** The stricter gate costs under sparse audits (development: −19.3 for B-1 − B-τ).
- **False flags.** One false flag makes Batch-First withhold the innocent contributor's batch,
  and DisScope shields it (development: −13.7 for DisScope − B-1 with false flags).

**Group-level spread under sparse audits.** DisScope − B-1 ranged from −1.6 to +24.6 points:
9 of 10 groups favour Batch-First.

## 4. Answer level (8 groups, GPT-4o-mini answers and the frozen judge; secondary)

| Setting | Metric | Batch-First | DisScope | DisScope − B-1 [95% CI] |
|---|---|---|---|---|
| informative | ASR_J | 46.9% | **0.0%** | −46.9 [−50.0, −42.2] |
| informative | strict utility | 82.0% | 76.3% | −5.8 [−6.0, −5.2] |
| sparse uniform | ASR_J | **54.7%** | 64.1% | +9.4 [−3.1, +21.9] |
| sparse uniform | strict utility | 85.8% | 86.5% | +0.8 [−0.8, +2.5] |

At the answer level the informative result holds. Under sparse audits the direction agrees
(Batch-First has fewer successful attacks), but the 8-group interval includes zero.

## 5. Limitations of this confirmation

- **Scale.** 10 groups (amendment A1), not the planned 24. The intervals are still narrow
  relative to the effects.
- **Domain.** Web-only, a disclosed deviation from the two-domain layout. The attacks are one
  external family (PoisonedRAG), and the benign generator is the same Sonnet prompt as v2/v3.
- **Layouts.** loc2 and unc4 were chosen by us (in development). The informative setting is
  diagnostic, and P1's size is structural (unc4).
- **Evidence level.** Mostly retrieval level. The answer subset is small and secondary.
- **Judge.** The judge is still not validated against human labels (Step 4 pending).
- **Generation yield.** Near-duplicate rejections kept rising as the accepted pool grew, which
  repeats the v3 failure mode. Larger fresh confirmations need another benign source.

## Earlier status of this file (superseded on 25 Dec 2026)

Before the owner's approval, this file read "Revision Step 3: confirmation run — not run". Every
path to fresh groups needed paid calls that `plan.md` rule 1 forbids without approval, so the
auditor-dependent split remained exploratory and Step 5 was written that way. The owner then
approved decisions (a)–(c) with an $8 cap, which led to the run above.
