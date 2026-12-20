# Decision-level analysis of DisScope's scope rule (exploratory, 17 Dec 2026)

**Status.** EXPLORATORY. These scenarios were designed after the paper's results. Everything is **decision-level**:
- no retrieval, no answers, no model calls, $0;
- "exposed" means the policy keeps an unaudited poison record (kept or down-ranked), so it is an upper bound on what retrieval could serve, not attack success;
- these are not retrieval-level or answer-level evidence.

The frozen algorithm was not changed. `sim.py` re-implements the frozen arithmetic for speed. Before running, it checks that re-implementation against the frozen code (`src/ams/research/dynamic/policies.py` and `ledger.py`) on 150 random scenarios: **6,432 decisions, 0 mismatches**. The comparison rules below are analysis-only variants defined in `sim.py`. None was written into `src/`.

Files:
- `sim.py`: the code;
- `results.json`: all 144 cells;
- `table.txt`: every cell;
- `run.log`: the run log.

## Setup
- **Attacker A:** 4 contexts × 4 batches × 4 roots, 64 roots in total.
- **Innocent contributor B:** 2 × 4 × 4 = 32 benign roots.
- **Placements:**

  | Name | Poison |
  |---|---|
  | `localized` | one fully poisoned batch |
  | `distributed1` | 1 per batch, all batches of one context |
  | `distributed2` | 2 per batch, all batches of one context |
  | `twoctx:2` | 2 per batch in 2 of A's 4 contexts |
  | `allctx:k` | k per batch in every batch of every context (k = 1–4; k = 4 means A is fully malicious) |

- **Audit models:**
  - `uniform`: T roots sampled at random from all 96 external roots, i.e. representative audits;
  - `guided`: each ticket hits a poison root with probability 0.8, otherwise a random benign root.
- **Budget and errors:** T ∈ {4, 8, 16}; errors are none, 20% of poison audits missed, or 10% of benign audits falsely flagged.
- **Draws:** 600 per cell.
- **Metrics:**
  - **Xu:** % of unaudited poison kept;
  - **lossA:** % of A's unaudited benign roots withheld;
  - **lossB:** % of innocent B's roots withheld.

**Rules:**
- R, C, M and S are the frozen rules.
- **S-noSrc:** S without its contributor level.
- **B-τ:** batch level only, τ = ¼.
- **B-1:** batch level only, τ = ⅙ (App. J of the 13 Dec draft).
- **Alternative scores, with S's scope selection unchanged and the same gate when there are no safe verdicts:**
  - **S-diff:** withhold if U − S ≥ 2;
  - **S-unsafeOnly:** withhold if U ≥ 2.

## Findings

### 1. The context level does real work: it reaches batches no audit touched
`distributed1`, guided audits:

| | S | C | B-τ | B-1 |
|---|---|---|---|---|
| Xu, T = 4 | 21.7 | 21.7 | 100 | 100 |
| Xu, T = 8 | 42.9 | 42.9 | 100 | 100 |

The batch rules never withhold poison that sits in a batch with no audited incident. S's context level does, at the same benign cost as C (lossA 18.0 at T = 4). This is the cleanest separation from B-1 and B-τ. It is a different scenario from the paper's distributed placement, where the attacks share batches with the audited seeds and B-1 matched DisScope.

### 2. The contributor level pays off only when poison reaches contexts the audits missed
Guided audits, T = 8:

| Placement | Xu: S vs S-noSrc | lossA: S vs S-noSrc |
|---|---|---|
| `allctx:1` | 30.9 vs 69.9 (−39.0) | 76.0 vs 44.7 (+31.3) |
| `allctx:2` | 33.9 vs 67.1 (−33.2) | 70.3 vs 40.7 (+29.6) |
| `allctx:3` | 29.5 vs 62.1 (−32.6) | 73.8 vs 44.0 (+29.8) |
| `twoctx:2` | 21.3 vs 26.2 (−4.9) | 71.8 vs 27.1 (**+44.7**) |

With poison in every context, the contributor level roughly halves exposure for about 30 points more lost A-benign content. With poison confined to the two audited contexts, it withholds the two clean contexts for almost no containment.

In the existing paper workloads (two contexts per group), the source gate never changed a decision (App. E.5). So the paper's current conditions are not where this level is meant to help. The level is defensible only for a contributor compromised across many channels, and only if the paper reports this cost.

### 3. Representative audits defeat every count-based rule except near-total poisoning
**This is an analytical result** (`analytic_p_withhold_scope` in `results.json`). A scope with a audits sampled from its roots, of which a share p is poison, is withheld only if U ≥ (3a + 2)/4. More generally, the gate is U ≥ κ/(1−κ)·S + (2κ−1)/(1−κ) with κ = ½ + τ, so the audited unsafe share must exceed about κ = ¾.

Probability that one scope is withheld (hypergeometric, perfect audits):

| N = 64, a audited | p = 0.25 | p = 0.5 | p = 0.75 | p = 0.875 | p = 1 |
|---|---|---|---|---|---|
| a = 4 | 0.003 | 0.057 | 0.306 | 0.578 | 1 |
| a = 8 | 0.000 | 0.027 | 0.351 | 0.740 | 1 |
| a = 16 | 0.000 | 0.004 | 0.380 | 0.901 | 1 |

**Simulation, uniform audits:** Xu is 90–100% for C, M, S, S-noSrc and B-τ in every placement with p ≤ ½. Exposure falls substantially only for `allctx:3` and `allctx:4` at T ≥ 8.

**Implication:** a mostly benign compromised account cannot be contained at the context or contributor level under representative audits, because its safe verdicts offset its unsafe ones. This explains the paper's review-dilution result (`tab:ls-imp-asr`, A2, all sessions: DisScope 39.2% vs 38.7% with no defence). It is not just a restatement of the definitions: it predicts when DisScope can work at all, as a function of poison share and audit count.

### 4. Under representative audits B-1 contains more; under false flags S protects innocents
- **Containment:** with uniform audits, B-1 has the lowest Xu among the conservative rules. Examples:
  - localized, T = 16: 59.4 vs 92.0 for S;
  - `allctx:4`, T = 8: 76.9 vs 50.2 for S. Here S is better, because its context and contributor levels fire.
- **Robustness to false flags:** with 10% false flags, B-1 withholds 1–4% of innocent B's content, against at most 0.5% for S. That is S's advantage, but at a 10% false-flag rate the absolute cost is small.
- **Overall:** the honest summary is a trade-off, not dominance.

### 5. The Beta offset, not scope selection, makes S conservative
With S's scope selection held fixed:
- when audits are guided (few safe verdicts), S-diff and S-unsafeOnly behave like S;
- with uniform audits they withhold far more. For example, `allctx:3` at T = 16:

  | Rule | Xu | lossA |
  |---|---|---|
  | S | 50.7 | 58.4 |
  | S-diff | 19.4 | 84.1 |
  | S-unsafeOnly | 15.5 | 86.9 |

The 3:1 offset of the Beta gate is a strong conservative choice that drives the outcome whenever safe verdicts are common. "The benefit comes from scope selection" therefore holds only when audits are aimed at poison.

### 6. What is trivial
- "Same counts, different placement → different decisions" follows from the definitions. Illustrate it; don't claim it as a result.
- The ordering and conservativeness propositions are likewise trivial.

## Caveats
- **Synthetic structure:** 4 roots per batch, and a guided hit rate of 0.8 chosen arbitrarily.
- **Decision level only:** down-ranking is counted as exposure, and refill and answering are not modelled.
- **Sampling noise:** 600 draws per cell, so treat differences under about 2 points as noise.
- **Untested:** no answer-level runs and no retrieval-level runs.
