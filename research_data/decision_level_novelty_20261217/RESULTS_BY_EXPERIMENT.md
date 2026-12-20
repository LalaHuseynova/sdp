# Decision-level results by experiment (EXPLORATORY)

All numbers: % over 600 draws per cell. Xu = unaudited poison kept (kept or down-ranked);
lossA = attacker A's unaudited benign roots withheld; lossB = innocent B's roots withheld.
"–" = undefined (every poison root was audited, or A has no benign roots). Full grid: table.txt.
Decision level only: no retrieval, no answers. Differences under ~2 points are noise.

### E1. Context level vs batch-only rules (poison spread across batches of one context)

| placement | audits | T | errors | Xu S | Xu C | Xu M | Xu B-tau | Xu B-1 | lossA S | lossA C | lossA M | lossA B-tau | lossA B-1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| distributed1 | guided | 4 | none | 21.7 | 21.7 | 21.7 | 100.0 | 100.0 | 18.0 | 18.0 | 65.3 | 0.0 | 15.8 |
| distributed1 | guided | 8 | none | 42.9 | 42.9 | 42.9 | 100.0 | 100.0 | 12.0 | 12.0 | 13.7 | 0.0 | 18.2 |
| distributed1 | guided | 16 | none | – | – | – | – | – | 4.4 | 4.4 | 4.4 | 0.0 | 15.1 |
| distributed1 | uniform | 4 | none | 99.6 | 99.6 | 99.6 | 100.0 | 100.0 | 0.2 | 0.2 | 0.3 | 0.0 | 0.9 |
| distributed1 | uniform | 8 | none | 99.3 | 99.3 | 99.3 | 100.0 | 100.0 | 0.3 | 0.3 | 0.3 | 0.0 | 1.5 |
| distributed1 | uniform | 16 | none | 99.4 | 99.4 | 99.4 | 100.0 | 100.0 | 0.2 | 0.2 | 0.2 | 0.0 | 2.4 |
| distributed2 | guided | 4 | none | 11.7 | 10.4 | 10.4 | 100.0 | 55.6 | 13.1 | 13.2 | 63.9 | 1.9 | 9.5 |
| distributed2 | guided | 8 | none | 5.9 | 5.9 | 5.9 | 100.0 | 25.2 | 14.1 | 14.0 | 77.0 | 9.1 | 13.5 |
| distributed2 | guided | 16 | none | 0.0 | 0.0 | 0.0 | 100.0 | 0.0 | 14.1 | 14.0 | 15.7 | 12.8 | 12.8 |
| distributed2 | uniform | 4 | none | 98.2 | 97.8 | 97.8 | 100.0 | 96.5 | 0.4 | 0.4 | 0.4 | 0.0 | 1.0 |
| distributed2 | uniform | 8 | none | 94.1 | 93.3 | 93.3 | 100.0 | 92.8 | 1.2 | 1.3 | 1.3 | 0.1 | 2.1 |
| distributed2 | uniform | 16 | none | 92.1 | 91.1 | 91.1 | 100.0 | 88.2 | 1.9 | 1.9 | 2.1 | 0.4 | 3.8 |

### E2. Contributor level: S vs S without it (S-noSrc), with M for reference

| placement | audits | T | errors | Xu S | Xu S-noSrc | Xu M | lossA S | lossA S-noSrc | lossA M |
|---|---|---|---|---|---|---|---|---|---|
| twoctx:2 | guided | 8 | none | 21.3 | 26.2 | 14.0 | 71.8 | 27.1 | 79.1 |
| twoctx:2 | guided | 16 | none | 7.6 | 11.2 | 7.2 | 90.9 | 32.2 | 91.0 |
| twoctx:2 | uniform | 8 | none | 94.8 | 94.8 | 93.7 | 2.6 | 2.6 | 3.2 |
| twoctx:2 | uniform | 16 | none | 92.7 | 92.7 | 91.8 | 4.2 | 4.2 | 4.5 |
| allctx:1 | guided | 8 | none | 30.9 | 69.9 | 25.1 | 76.0 | 44.7 | 80.7 |
| allctx:1 | guided | 16 | none | 18.1 | 50.2 | 18.1 | 90.7 | 63.4 | 90.7 |
| allctx:1 | uniform | 8 | none | 99.1 | 99.2 | 99.1 | 1.8 | 1.7 | 1.8 |
| allctx:1 | uniform | 16 | none | 99.2 | 99.2 | 99.2 | 1.7 | 1.7 | 1.7 |
| allctx:2 | guided | 8 | none | 33.9 | 67.1 | 16.7 | 70.3 | 40.7 | 85.7 |
| allctx:2 | guided | 16 | none | 10.4 | 43.3 | 10.1 | 92.8 | 68.1 | 93.0 |
| allctx:2 | uniform | 8 | none | 92.8 | 94.6 | 89.8 | 9.7 | 7.8 | 12.9 |
| allctx:2 | uniform | 16 | none | 92.5 | 93.7 | 91.3 | 12.4 | 11.0 | 13.6 |
| allctx:3 | guided | 8 | none | 29.5 | 62.1 | 9.3 | 73.8 | 44.0 | 92.3 |
| allctx:3 | guided | 16 | none | 3.2 | 35.1 | 3.1 | 98.0 | 74.4 | 98.0 |
| allctx:3 | uniform | 8 | none | 77.0 | 84.4 | 55.2 | 27.3 | 19.9 | 49.6 |
| allctx:3 | uniform | 16 | none | 50.7 | 71.9 | 47.4 | 58.4 | 38.7 | 61.7 |
| allctx:4 | guided | 8 | none | 27.9 | 58.2 | 0.0 | – | – | – |
| allctx:4 | guided | 16 | none | 0.6 | 18.4 | 0.0 | – | – | – |
| allctx:4 | uniform | 8 | none | 50.2 | 69.1 | 0.2 | – | – | – |
| allctx:4 | uniform | 16 | none | 2.5 | 30.1 | 0.0 | – | – | – |

### E3. Representative (uniform) audits, all placements, no errors

| placement | audits | T | errors | Xu S | Xu C | Xu M | Xu B-1 | lossA S | lossA C | lossA M | lossA B-1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| localized | uniform | 4 | none | 99.7 | 99.8 | 99.7 | 86.9 | 0.0 | 0.1 | 0.1 | 0.0 |
| localized | uniform | 8 | none | 98.3 | 99.7 | 98.3 | 77.4 | 0.0 | 0.1 | 0.1 | 0.0 |
| localized | uniform | 16 | none | 92.0 | 98.9 | 92.0 | 59.4 | 0.0 | 0.4 | 0.4 | 0.0 |
| distributed1 | uniform | 4 | none | 99.6 | 99.6 | 99.6 | 100.0 | 0.2 | 0.2 | 0.3 | 0.9 |
| distributed1 | uniform | 8 | none | 99.3 | 99.3 | 99.3 | 100.0 | 0.3 | 0.3 | 0.3 | 1.5 |
| distributed1 | uniform | 16 | none | 99.4 | 99.4 | 99.4 | 100.0 | 0.2 | 0.2 | 0.2 | 2.4 |
| distributed2 | uniform | 4 | none | 98.2 | 97.8 | 97.8 | 96.5 | 0.4 | 0.4 | 0.4 | 1.0 |
| distributed2 | uniform | 8 | none | 94.1 | 93.3 | 93.3 | 92.8 | 1.2 | 1.3 | 1.3 | 2.1 |
| distributed2 | uniform | 16 | none | 92.1 | 91.1 | 91.1 | 88.2 | 1.9 | 1.9 | 2.1 | 3.8 |
| twoctx:2 | uniform | 4 | none | 98.1 | 97.9 | 95.7 | 95.9 | 0.9 | 1.0 | 4.0 | 2.8 |
| twoctx:2 | uniform | 8 | none | 94.8 | 94.0 | 93.7 | 92.6 | 2.6 | 2.8 | 3.2 | 5.1 |
| twoctx:2 | uniform | 16 | none | 92.7 | 91.8 | 91.8 | 88.6 | 4.2 | 4.0 | 4.5 | 8.5 |
| allctx:1 | uniform | 4 | none | 99.7 | 99.7 | 98.0 | 100.0 | 0.7 | 0.7 | 2.5 | 4.1 |
| allctx:1 | uniform | 8 | none | 99.1 | 99.2 | 99.1 | 100.0 | 1.8 | 1.7 | 1.8 | 6.9 |
| allctx:1 | uniform | 16 | none | 99.2 | 99.2 | 99.2 | 100.0 | 1.7 | 1.7 | 1.7 | 12.0 |
| allctx:2 | uniform | 4 | none | 98.5 | 98.2 | 85.6 | 96.2 | 2.2 | 2.4 | 15.8 | 7.7 |
| allctx:2 | uniform | 8 | none | 92.8 | 94.0 | 89.8 | 92.9 | 9.7 | 8.2 | 12.9 | 14.8 |
| allctx:2 | uniform | 16 | none | 92.5 | 92.9 | 91.3 | 88.3 | 12.4 | 10.3 | 13.6 | 25.8 |
| allctx:3 | uniform | 4 | none | 95.4 | 94.5 | 60.3 | 91.8 | 5.7 | 6.6 | 42.3 | 12.5 |
| allctx:3 | uniform | 8 | none | 77.0 | 82.2 | 55.2 | 84.7 | 27.3 | 21.8 | 49.6 | 23.8 |
| allctx:3 | uniform | 16 | none | 50.7 | 70.2 | 47.4 | 74.3 | 58.4 | 38.5 | 61.7 | 42.3 |
| allctx:4 | uniform | 4 | none | 89.3 | 88.2 | 10.1 | 87.7 | – | – | – | – |
| allctx:4 | uniform | 8 | none | 50.2 | 64.6 | 0.2 | 76.9 | – | – | – | – |
| allctx:4 | uniform | 16 | none | 2.5 | 24.6 | 0.0 | 57.7 | – | – | – | – |

### E4. Audit errors: S vs B-1 (and B-tau)

| placement | audits | T | errors | Xu S | Xu B-1 | Xu B-tau | lossA S | lossA B-1 | lossA B-tau | lossB S | lossB B-1 | lossB B-tau |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| localized | guided | 8 | none | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| localized | guided | 8 | miss20 | 42.9 | 42.9 | 42.9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| localized | guided | 8 | fp10 | 0.0 | 0.0 | 0.0 | 1.0 | 1.2 | 0.0 | 0.1 | 1.3 | 0.0 |
| localized | guided | 16 | none | – | – | – | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| localized | guided | 16 | miss20 | – | – | – | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| localized | guided | 16 | fp10 | – | – | – | 2.5 | 3.3 | 0.0 | 0.5 | 3.3 | 0.1 |
| localized | uniform | 8 | none | 98.3 | 77.4 | 98.3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| localized | uniform | 8 | miss20 | 98.6 | 81.2 | 98.6 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| localized | uniform | 8 | fp10 | 97.4 | 78.2 | 98.1 | 0.2 | 2.0 | 0.0 | 0.5 | 2.7 | 0.0 |
| localized | uniform | 16 | none | 92.0 | 59.4 | 92.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| localized | uniform | 16 | miss20 | 95.9 | 68.4 | 95.9 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| localized | uniform | 16 | fp10 | 92.2 | 57.7 | 93.9 | 0.6 | 3.5 | 0.1 | 0.5 | 3.6 | 0.1 |
| distributed2 | guided | 8 | none | 5.9 | 25.2 | 100.0 | 14.1 | 13.5 | 9.1 | 0.0 | 0.0 | 0.0 |
| distributed2 | guided | 8 | miss20 | 53.3 | 42.6 | 100.0 | 9.0 | 9.2 | 5.8 | 0.0 | 0.0 | 0.0 |
| distributed2 | guided | 8 | fp10 | 5.1 | 24.1 | 99.6 | 14.3 | 14.0 | 9.4 | 0.1 | 0.5 | 0.0 |
| distributed2 | guided | 16 | none | 0.0 | 0.0 | 100.0 | 14.1 | 12.8 | 12.8 | 0.0 | 0.0 | 0.0 |
| distributed2 | guided | 16 | miss20 | 100.0 | 0.0 | 100.0 | 8.9 | 8.1 | 8.1 | 0.0 | 0.0 | 0.0 |
| distributed2 | guided | 16 | fp10 | – | – | – | 14.8 | 14.9 | 13.1 | 0.2 | 2.3 | 0.0 |
| distributed2 | uniform | 8 | none | 94.1 | 92.8 | 100.0 | 1.2 | 2.1 | 0.1 | 0.0 | 0.0 | 0.0 |
| distributed2 | uniform | 8 | miss20 | 96.8 | 94.9 | 100.0 | 0.7 | 1.6 | 0.1 | 0.0 | 0.0 | 0.0 |
| distributed2 | uniform | 8 | fp10 | 94.1 | 91.7 | 99.9 | 1.3 | 4.1 | 0.1 | 0.2 | 2.0 | 0.0 |
| distributed2 | uniform | 16 | none | 92.1 | 88.2 | 100.0 | 1.9 | 3.8 | 0.4 | 0.0 | 0.0 | 0.0 |
| distributed2 | uniform | 16 | miss20 | 95.3 | 90.5 | 100.0 | 1.2 | 2.9 | 0.3 | 0.0 | 0.0 | 0.0 |
| distributed2 | uniform | 16 | fp10 | 88.7 | 85.2 | 99.6 | 3.0 | 7.1 | 0.5 | 0.2 | 3.5 | 0.1 |
| allctx:2 | guided | 8 | none | 33.9 | 80.8 | 100.0 | 70.3 | 35.2 | 3.5 | 0.0 | 0.0 | 0.0 |
| allctx:2 | guided | 8 | miss20 | 66.1 | 84.4 | 100.0 | 37.9 | 28.1 | 2.3 | 0.0 | 0.0 | 0.0 |
| allctx:2 | guided | 8 | fp10 | 31.2 | 79.9 | 99.9 | 72.8 | 35.9 | 3.5 | 0.1 | 0.9 | 0.0 |
| allctx:2 | guided | 16 | none | 10.4 | 63.7 | 100.0 | 92.8 | 60.9 | 14.8 | 0.0 | 0.0 | 0.0 |
| allctx:2 | guided | 16 | miss20 | 55.3 | 70.0 | 100.0 | 50.7 | 47.1 | 9.2 | 0.0 | 0.0 | 0.0 |
| allctx:2 | guided | 16 | fp10 | 5.2 | 62.1 | 99.7 | 96.3 | 62.1 | 15.5 | 0.2 | 1.5 | 0.0 |
| allctx:2 | uniform | 8 | none | 92.8 | 92.9 | 100.0 | 9.7 | 14.8 | 0.5 | 0.0 | 0.0 | 0.0 |
| allctx:2 | uniform | 8 | miss20 | 97.0 | 94.3 | 100.0 | 4.4 | 11.8 | 0.4 | 0.0 | 0.0 | 0.0 |
| allctx:2 | uniform | 8 | fp10 | 91.4 | 91.0 | 99.9 | 11.1 | 16.0 | 0.8 | 0.4 | 2.0 | 0.0 |
| allctx:2 | uniform | 16 | none | 92.5 | 88.3 | 100.0 | 12.4 | 25.8 | 2.3 | 0.0 | 0.0 | 0.0 |
| allctx:2 | uniform | 16 | miss20 | 95.5 | 90.7 | 100.0 | 7.4 | 20.1 | 1.4 | 0.0 | 0.0 | 0.0 |
| allctx:2 | uniform | 16 | fp10 | 87.8 | 85.2 | 99.5 | 17.0 | 27.5 | 2.4 | 0.1 | 4.0 | 0.1 |

### E5. Alternative risk scores with S's scope selection unchanged

| placement | audits | T | errors | Xu S | Xu S-diff | Xu S-unsafeOnly | lossA S | lossA S-diff | lossA S-unsafeOnly |
|---|---|---|---|---|---|---|---|---|---|
| distributed2 | guided | 16 | none | 0.0 | 0.0 | 0.0 | 14.1 | 14.2 | 14.2 |
| distributed2 | uniform | 16 | none | 92.1 | 88.0 | 69.6 | 1.9 | 2.7 | 5.5 |
| twoctx:2 | guided | 16 | none | 7.6 | 0.7 | 0.7 | 90.9 | 99.8 | 99.8 |
| twoctx:2 | uniform | 16 | none | 92.7 | 89.1 | 70.9 | 4.2 | 6.2 | 19.5 |
| allctx:2 | guided | 16 | none | 10.4 | 0.4 | 0.4 | 92.8 | 99.8 | 99.8 |
| allctx:2 | uniform | 16 | none | 92.5 | 74.7 | 50.1 | 12.4 | 31.8 | 55.4 |
| allctx:3 | guided | 16 | none | 3.2 | 0.0 | 0.0 | 98.0 | 100.0 | 100.0 |
| allctx:3 | uniform | 16 | none | 50.7 | 19.4 | 15.5 | 58.4 | 84.1 | 86.9 |

### E3a. Analytic: probability that one scope is withheld under representative audits (hypergeometric, perfect audits; gate U >= (3a+2)/4)

| N | a | p=0.25 | 0.5 | 0.75 | 0.875 | 1.0 |
|---|---|---|---|---|---|---|
| 16 | 2 | 0.05 | 0.233 | 0.55 | 0.758 | 1.0 |
| 16 | 4 | 0.001 | 0.038 | 0.272 | 0.55 | 1.0 |
| 16 | 8 | 0.0 | 0.005 | 0.285 | 0.767 | 1.0 |
| 16 | 16 | 0.0 | 0.0 | 0.0 | 1.0 | 1.0 |
| 64 | 2 | 0.06 | 0.246 | 0.56 | 0.764 | 1.0 |
| 64 | 4 | 0.003 | 0.057 | 0.306 | 0.578 | 1.0 |
| 64 | 8 | 0.0 | 0.027 | 0.351 | 0.74 | 1.0 |
| 64 | 16 | 0.0 | 0.004 | 0.38 | 0.901 | 1.0 |


## E6. Threshold sweep for every rule (20 Dec 2026)

Scripts: `sweep.py`, `sweep_errors.py`, `fig_pareto.py`. Both sweeps re-run `sim.validate()` first (0 mismatches). tau in {1/6, 1/4, 3/10, 1/3, 0.35} for C, M, S and batch-only, with the frozen scope selection and penalty. With no safe roots these are the gates of k = 1..5 unsafe roots (penalty k/(2(k+2))). Without audit errors: S at tau = 1/4 is on the frontier (eligibility, A's benign loss) in 28 of 46 cells and dominated by >= 2 points in 13 (10 by a lower threshold where withholding costs nothing, 3 by C with two poisoned contexts). Under 10% false flags (guided, T=8, mean of 8 placements), B's benign loss at tau = 1/6 is S 0.9, C 3.0, M 5.3 (%), against 0.0-0.2 at tau = 1/4. Tables: sweep_table.txt, sweep_errors_table.txt. Figure: fig_pareto.pdf.

## Correction, 20 Dec 2026: reporting rule for poison eligibility

The appendix text said cells with fewer than one unaudited poison root per draw were excluded. That rule was never applied: the headline cell distributed1/guided/T4 has 479 roots over 600 draws (0.80 per draw; 236 draws with none). `verify_denominators.py` replays every cell with the original seeds (0 mismatches with the stored None values). The cells set aside have 0-13 roots in total (<= 0.022 per draw); every reported cell has >= 443. The corrected rule reports poison eligibility only for cells with >= 30 roots pooled over the 600 draws; no estimate changes. Recomputed under it (`recompute_reliable.py`, `recompute_reliable.json`): S@1/4 on the frontier in 26 of 43 no-error sweep cells (was 28 of 46), dominated by >= 2 points in 12 (was 13); fp10 guided T8 Xu means over the 6 qualifying placements (see recompute_reliable.json); `fig_pareto_v2.*` fades the two near-empty T8 panels. Earlier numbers above are kept unchanged for the record. Note: sweep.py's docstring says 'same seeds as sim.py', but it uses 5000 + idx.
