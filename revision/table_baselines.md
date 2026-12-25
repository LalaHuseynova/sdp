# Manuscript-ready baseline tables (generated; see evidence_audit.md)

## (a) 24 locked-test groups, retrieval level, post-hoc for B-tau/B-1 (in %)

| Rule | Loc Xu | Loc Xf | Dis Xu | Dis Xf | Loc+fp1 Xu | Loc+fp1 Xf | Loc+fp1 B |
|---|---|---|---|---|---|---|---|
| Record-only | 76.0 | 91.0 | 76.0 | 91.0 | 76.0 | 91.0 | 91.7 |
| Context-wide | 0.0 | 65.8 | 0.0 | 65.8 | 0.0 | 65.8 | 91.7 |
| B-tau | 0.0 | 91.0 | 72.9 | 91.0 | 0.0 | 91.0 | 91.6 |
| B-1 | 0.0 | 91.0 | 0.0 | 65.8 | 0.0 | 77.5 | 69.2 |
| DisScope | 0.0 | 91.0 | 0.0 | 65.8 | 0.0 | 91.0 | 91.6 |

Paired differences (points, 95% group bootstrap, 24 groups):

- Localized, DisScope − B-1: Xu +0.0 [+0.0, +0.0]; Xf +0.0 [+0.0, +0.0]; B +0.0 [+0.0, +0.0]
- Localized, DisScope − B-τ: Xu +0.0 [+0.0, +0.0]; Xf +0.0 [+0.0, +0.0]; B +0.0 [+0.0, +0.0]
- Distributed, DisScope − B-1: Xu +0.0 [+0.0, +0.0]; Xf +0.0 [+0.0, +0.0]; B +0.0 [+0.0, +0.0]
- Distributed, DisScope − B-τ: Xu -72.9 [-82.3, -61.5]; Xf -25.2 [-26.7, -23.3]; B +0.0 [+0.0, +0.0]
- Localized + 1 false flag, DisScope − B-1: Xu +0.0 [+0.0, +0.0]; Xf +13.4 [+12.7, +14.1]; B +22.4 [+21.1, +23.6]
- Localized + 1 false flag, DisScope − B-τ: Xu +0.0 [+0.0, +0.0]; Xf +0.0 [+0.0, +0.0]; B +0.0 [+0.0, +0.0]

## (b) 8 development groups, mean loss L = Xu + (1 - Xf) in points (exploratory)

| Auditor (cells) | Record-only | Context-wide | Contributor-wide | B-tau | B-1 | DisScope | Gate B-1 − B-tau | Scope DisScope − B-tau | DisScope − B-1 |
|---|---|---|---|---|---|---|---|---|---|
| Finds attacks, true (10) | 104.4 | 33.0 | 33.0 | 51.3 | 26.8 | 19.0 | -24.4 [-25.9, -22.2] | -32.3 [-34.9, -28.7] | -7.9 [-9.0, -6.5] |
| Finds attacks, false flags (24) | 104.4 | 43.2 | 62.2 | 42.7 | 37.4 | 23.8 | -5.2 [-7.5, -2.5] | -18.9 [-20.7, -16.1] | -13.7 [-14.6, -12.8] |
| Random audits (60) | 105.3 | 102.8 | 93.6 | 97.9 | 78.6 | 96.5 | -19.3 [-20.9, -17.5] | -1.4 [-2.0, -0.9] | +17.9 [+16.1, +19.3] |
| Detector-guided (40) | 104.2 | 100.1 | 91.2 | 96.3 | 77.1 | 94.7 | -19.2 [-22.7, -15.5] | -1.6 [-3.2, -0.5] | +17.5 [+14.1, +20.6] |
| All author-chosen cells (134) | 104.7 | 86.1 | 82.8 | 84.1 | 66.9 | 77.1 | -17.1 [-18.8, -15.5] | -6.9 [-7.9, -6.1] | +10.2 [+9.0, +11.3] |

