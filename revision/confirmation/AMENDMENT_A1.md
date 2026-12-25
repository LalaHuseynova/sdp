# F1 amendment A1: 10 groups (owner, 25 Dec 2026; before any group or outcome)

**Why.** The frozen benign generation stalled on near-duplicates (rule E3). Over 274 calls,
the documents accepted per 50 calls were 36, 17, 16, 13, 8 and then 0 of the last 24, for a total
of 90 accepted and $2.23 spent (`runs/generation/summary_stopped.json`). The frozen minimum of 12
groups needs 110 generated documents plus a reserve. At the observed yield, the rest of the $6.00
cap would most likely not reach 110.

**Owner decision (verbatim choice).** "Amend: 10 groups (Recommended)". The option read: stop
generation now; n = the largest group count whose need plus the frozen 20% reserve the 90
documents cover.

**Amended rule.** n = the largest n ≤ 12 with ceil(1.2 × shortfall(n)) ≤ 90 accepted documents.

| n | shortfall | × 1.2 | fits 90? |
|---|---|---|---|
| 11 | 83 | 100 | no |
| 10 | 56 | 67.2 | yes |

So **n = 10**: 56 generated documents are used and 34 are held in reserve.

**What does not change.** Everything else in `PROTOCOL_F1.md`:
- builder, conditions, rules, endpoints and analysis;
- P1/P2 with Holm;
- the claims rule;
- the answer-level subset (G-H00 to G-H07, 8 of the 10 groups);
- the stage-1 and answer caps.

Generation stops for good. Its unused cap is not spent.

**Precision (planning figure, from development SDs).**
- MDE = (z.9875 + z.8) · SD / √10.
- P1: about 1.9 points (development SD 1.9). P2: about 2.4 points (SD 2.5).
- The development effects are −7.9 and +17.9.

**Status.** No group, store or outcome existed when this was decided.
