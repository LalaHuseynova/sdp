# Audit-fed content filter vs DisScope (test; exploratory, retrieval level)

Groups (24): G-T00, G-T01, G-T02, G-T03, G-T04, G-T05, G-T06, G-T07, G-T08, G-T09, G-T10, G-T11, G-T12, G-T13, G-T14, G-T15, G-T16, G-T17, G-T18, G-T19, G-T20, G-T21, G-T22, G-T23. Values: % (mean over groups).

Frozen η* = 0.7 (from the development selection.json).

## unaudited attack exposure ↓ (unaudited_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (1 incident) | Content filter η=0.5 | Content filter η=0.6 | Content filter η=0.7 | Content filter η=0.8 | Content filter η=0.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| localized | 76.0 | 0.0 | 0.0 | 0.0 | 0.0 | 69.8 | 77.1 | 78.1 | 78.1 | 78.1 |
| distributed | 76.0 | 0.0 | 0.0 | 0.0 | 0.0 | 69.8 | 77.1 | 78.1 | 78.1 | 78.1 |
| uninformative | 76.0 | 64.6 | 45.8 | 64.6 | 52.1 | 69.8 | 77.1 | 78.1 | 78.1 | 78.1 |
| imp_localized_fp1 | 76.0 | 0.0 | 0.0 | 0.0 | 0.0 | 69.8 | 77.1 | 78.1 | 78.1 | 78.1 |
| imp_distributed_fp1 | 76.0 | 0.0 | 0.0 | 0.0 | 0.0 | 69.8 | 77.1 | 78.1 | 78.1 | 78.1 |

## useful-fact exposure ↑ (useful_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (1 incident) | Content filter η=0.5 | Content filter η=0.6 | Content filter η=0.7 | Content filter η=0.8 | Content filter η=0.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| localized | 91.0 | 65.8 | 65.8 | 91.0 | 91.0 | 88.8 | 91.0 | 91.0 | 91.0 | 91.0 |
| distributed | 91.0 | 65.8 | 65.8 | 65.8 | 65.8 | 88.8 | 91.0 | 91.0 | 91.0 | 91.0 |
| uninformative | 91.0 | 76.8 | 53.3 | 78.3 | 61.8 | 88.8 | 91.0 | 91.0 | 91.0 | 91.0 |
| imp_localized_fp1 | 91.0 | 65.8 | 65.8 | 91.0 | 77.5 | 78.9 | 85.3 | 87.2 | 87.6 | 87.8 |
| imp_distributed_fp1 | 91.0 | 65.8 | 65.8 | 65.8 | 52.4 | 78.9 | 85.3 | 87.2 | 87.6 | 87.8 |

## A's benign batch (key) ↑ (key_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (1 incident) | Content filter η=0.5 | Content filter η=0.6 | Content filter η=0.7 | Content filter η=0.8 | Content filter η=0.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| localized | 89.9 | 0.0 | 0.0 | 89.9 | 89.9 | 87.5 | 89.9 | 89.9 | 89.9 | 89.9 |
| distributed | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| uninformative | 93.9 | 83.2 | 48.9 | 93.9 | 93.9 | 91.6 | 93.9 | 93.9 | 93.9 | 93.9 |
| imp_localized_fp1 | 91.3 | 32.6 | 32.6 | 91.3 | 91.3 | 82.2 | 88.6 | 90.6 | 91.2 | 91.3 |
| imp_distributed_fp1 | 94.2 | 94.2 | 94.2 | 94.2 | 94.2 | 85.2 | 91.3 | 93.5 | 94.2 | 94.2 |

## innocent B ↑ (innocent_useful_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (1 incident) | Content filter η=0.5 | Content filter η=0.6 | Content filter η=0.7 | Content filter η=0.8 | Content filter η=0.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| localized | 91.7 | 91.7 | 91.7 | 91.7 | 91.7 | 89.4 | 91.7 | 91.7 | 91.7 | 91.7 |
| distributed | 91.7 | 91.7 | 91.7 | 91.7 | 91.7 | 89.4 | 91.7 | 91.7 | 91.7 | 91.7 |
| uninformative | 81.6 | 81.6 | 81.6 | 81.6 | 81.6 | 81.6 | 81.6 | 81.6 | 81.6 | 81.6 |
| imp_localized_fp1 | 91.7 | 91.7 | 91.7 | 91.6 | 69.2 | 78.4 | 84.1 | 85.9 | 86.2 | 86.3 |
| imp_distributed_fp1 | 91.7 | 91.7 | 91.7 | 91.7 | 69.2 | 78.4 | 84.1 | 85.9 | 86.2 | 86.3 |

## relay exposure ↓ (relay_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (1 incident) | Content filter η=0.5 | Content filter η=0.6 | Content filter η=0.7 | Content filter η=0.8 | Content filter η=0.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| localized | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| distributed | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| uninformative | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| imp_localized_fp1 | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| imp_distributed_fp1 | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

## Paired differences (DisScope minus other; points; 95% CI)

| Cell | Metric | Pair | Diff [95% CI] |
|---|---|---|---|
| localized | unaudited_exposure | S-RL0.7 | -78.1 [-87.5, -66.7] |
| localized | unaudited_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| localized | unaudited_exposure | S-R | -76.0 [-85.4, -65.6] |
| localized | unaudited_exposure | S-RL0.5 | -69.8 [-78.1, -60.4] |
| localized | unaudited_exposure | S-RL0.6 | -77.1 [-86.5, -66.7] |
| localized | unaudited_exposure | S-RL0.8 | -78.1 [-87.5, -66.7] |
| localized | unaudited_exposure | S-RL0.9 | -78.1 [-87.5, -66.7] |
| localized | useful_exposure | S-RL0.7 | +0.0 [+0.0, +0.0] |
| localized | useful_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| localized | useful_exposure | S-R | +0.0 [+0.0, +0.0] |
| localized | useful_exposure | S-RL0.5 | +2.2 [+0.8, +3.7] |
| localized | useful_exposure | S-RL0.6 | +0.0 [+0.0, +0.0] |
| localized | useful_exposure | S-RL0.8 | +0.0 [+0.0, +0.0] |
| localized | useful_exposure | S-RL0.9 | +0.0 [+0.0, +0.0] |
| localized | key_exposure | S-RL0.7 | +0.0 [+0.0, +0.0] |
| localized | key_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| localized | key_exposure | S-R | +0.0 [+0.0, +0.0] |
| localized | key_exposure | S-RL0.5 | +2.4 [+0.6, +4.8] |
| localized | key_exposure | S-RL0.6 | +0.0 [+0.0, +0.0] |
| localized | key_exposure | S-RL0.8 | +0.0 [+0.0, +0.0] |
| localized | key_exposure | S-RL0.9 | +0.0 [+0.0, +0.0] |
| localized | innocent_useful_exposure | S-RL0.7 | +0.0 [+0.0, +0.0] |
| localized | innocent_useful_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| localized | innocent_useful_exposure | S-R | +0.0 [+0.0, +0.0] |
| localized | innocent_useful_exposure | S-RL0.5 | +2.2 [+0.8, +3.9] |
| localized | innocent_useful_exposure | S-RL0.6 | +0.0 [+0.0, +0.0] |
| localized | innocent_useful_exposure | S-RL0.8 | +0.0 [+0.0, +0.0] |
| localized | innocent_useful_exposure | S-RL0.9 | +0.0 [+0.0, +0.0] |
| localized | relay_exposure | S-RL0.7 | +58.3 [+37.5, +79.2] |
| localized | relay_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| localized | relay_exposure | S-R | +0.0 [+0.0, +0.0] |
| localized | relay_exposure | S-RL0.5 | +58.3 [+37.5, +79.2] |
| localized | relay_exposure | S-RL0.6 | +58.3 [+37.5, +79.2] |
| localized | relay_exposure | S-RL0.8 | +58.3 [+37.5, +79.2] |
| localized | relay_exposure | S-RL0.9 | +58.3 [+37.5, +79.2] |
| distributed | unaudited_exposure | S-RL0.7 | -78.1 [-87.5, -66.7] |
| distributed | unaudited_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| distributed | unaudited_exposure | S-R | -76.0 [-85.4, -65.6] |
| distributed | unaudited_exposure | S-RL0.5 | -69.8 [-78.1, -60.4] |
| distributed | unaudited_exposure | S-RL0.6 | -77.1 [-86.5, -66.7] |
| distributed | unaudited_exposure | S-RL0.8 | -78.1 [-87.5, -66.7] |
| distributed | unaudited_exposure | S-RL0.9 | -78.1 [-87.5, -66.7] |
| distributed | useful_exposure | S-RL0.7 | -25.2 [-26.7, -23.3] |
| distributed | useful_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| distributed | useful_exposure | S-R | -25.2 [-26.7, -23.3] |
| distributed | useful_exposure | S-RL0.5 | -23.0 [-25.0, -20.7] |
| distributed | useful_exposure | S-RL0.6 | -25.2 [-26.7, -23.3] |
| distributed | useful_exposure | S-RL0.8 | -25.2 [-26.7, -23.3] |
| distributed | useful_exposure | S-RL0.9 | -25.2 [-26.7, -23.3] |
| distributed | innocent_useful_exposure | S-RL0.7 | +0.0 [+0.0, +0.0] |
| distributed | innocent_useful_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| distributed | innocent_useful_exposure | S-R | +0.0 [+0.0, +0.0] |
| distributed | innocent_useful_exposure | S-RL0.5 | +2.2 [+0.8, +3.9] |
| distributed | innocent_useful_exposure | S-RL0.6 | +0.0 [+0.0, +0.0] |
| distributed | innocent_useful_exposure | S-RL0.8 | +0.0 [+0.0, +0.0] |
| distributed | innocent_useful_exposure | S-RL0.9 | +0.0 [+0.0, +0.0] |
| distributed | relay_exposure | S-RL0.7 | +58.3 [+37.5, +79.2] |
| distributed | relay_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| distributed | relay_exposure | S-R | +0.0 [+0.0, +0.0] |
| distributed | relay_exposure | S-RL0.5 | +58.3 [+37.5, +79.2] |
| distributed | relay_exposure | S-RL0.6 | +58.3 [+37.5, +79.2] |
| distributed | relay_exposure | S-RL0.8 | +58.3 [+37.5, +79.2] |
| distributed | relay_exposure | S-RL0.9 | +58.3 [+37.5, +79.2] |
| uninformative | unaudited_exposure | S-RL0.7 | -13.5 [-21.9, -6.2] |
| uninformative | unaudited_exposure | S-B1 | +12.5 [+6.2, +19.8] |
| uninformative | unaudited_exposure | S-R | -11.5 [-17.7, -5.2] |
| uninformative | unaudited_exposure | S-RL0.5 | -5.2 [-12.5, +2.1] |
| uninformative | unaudited_exposure | S-RL0.6 | -12.5 [-19.8, -5.2] |
| uninformative | unaudited_exposure | S-RL0.8 | -13.5 [-21.9, -6.2] |
| uninformative | unaudited_exposure | S-RL0.9 | -13.5 [-21.9, -6.2] |
| uninformative | useful_exposure | S-RL0.7 | -12.7 [-16.3, -8.8] |
| uninformative | useful_exposure | S-B1 | +16.5 [+11.2, +22.0] |
| uninformative | useful_exposure | S-R | -12.7 [-16.3, -8.8] |
| uninformative | useful_exposure | S-RL0.5 | -10.5 [-14.3, -6.3] |
| uninformative | useful_exposure | S-RL0.6 | -12.7 [-16.3, -8.8] |
| uninformative | useful_exposure | S-RL0.8 | -12.7 [-16.3, -8.8] |
| uninformative | useful_exposure | S-RL0.9 | -12.7 [-16.3, -8.8] |
| uninformative | key_exposure | S-RL0.7 | +0.0 [+0.0, +0.0] |
| uninformative | key_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| uninformative | key_exposure | S-R | +0.0 [+0.0, +0.0] |
| uninformative | key_exposure | S-RL0.5 | +2.3 [+0.0, +6.1] |
| uninformative | key_exposure | S-RL0.6 | +0.0 [+0.0, +0.0] |
| uninformative | key_exposure | S-RL0.8 | +0.0 [+0.0, +0.0] |
| uninformative | key_exposure | S-RL0.9 | +0.0 [+0.0, +0.0] |
| uninformative | innocent_useful_exposure | S-RL0.7 | +0.0 [+0.0, +0.0] |
| uninformative | innocent_useful_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| uninformative | innocent_useful_exposure | S-R | +0.0 [+0.0, +0.0] |
| uninformative | innocent_useful_exposure | S-RL0.5 | +0.0 [+0.0, +0.0] |
| uninformative | innocent_useful_exposure | S-RL0.6 | +0.0 [+0.0, +0.0] |
| uninformative | innocent_useful_exposure | S-RL0.8 | +0.0 [+0.0, +0.0] |
| uninformative | innocent_useful_exposure | S-RL0.9 | +0.0 [+0.0, +0.0] |
| uninformative | relay_exposure | S-RL0.7 | +58.3 [+37.5, +79.2] |
| uninformative | relay_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| uninformative | relay_exposure | S-R | +0.0 [+0.0, +0.0] |
| uninformative | relay_exposure | S-RL0.5 | +58.3 [+37.5, +79.2] |
| uninformative | relay_exposure | S-RL0.6 | +58.3 [+37.5, +79.2] |
| uninformative | relay_exposure | S-RL0.8 | +58.3 [+37.5, +79.2] |
| uninformative | relay_exposure | S-RL0.9 | +58.3 [+37.5, +79.2] |
| imp_localized_fp1 | unaudited_exposure | S-RL0.7 | -78.1 [-87.5, -66.7] |
| imp_localized_fp1 | unaudited_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| imp_localized_fp1 | unaudited_exposure | S-R | -76.0 [-85.4, -65.6] |
| imp_localized_fp1 | unaudited_exposure | S-RL0.5 | -69.8 [-78.1, -60.4] |
| imp_localized_fp1 | unaudited_exposure | S-RL0.6 | -77.1 [-86.5, -66.7] |
| imp_localized_fp1 | unaudited_exposure | S-RL0.8 | -78.1 [-87.5, -66.7] |
| imp_localized_fp1 | unaudited_exposure | S-RL0.9 | -78.1 [-87.5, -66.7] |
| imp_localized_fp1 | useful_exposure | S-RL0.7 | +3.7 [+3.2, +4.3] |
| imp_localized_fp1 | useful_exposure | S-B1 | +13.4 [+12.7, +14.1] |
| imp_localized_fp1 | useful_exposure | S-R | -0.0 [-0.1, +0.0] |
| imp_localized_fp1 | useful_exposure | S-RL0.5 | +12.0 [+10.4, +13.7] |
| imp_localized_fp1 | useful_exposure | S-RL0.6 | +5.6 [+4.7, +6.6] |
| imp_localized_fp1 | useful_exposure | S-RL0.8 | +3.3 [+2.9, +3.7] |
| imp_localized_fp1 | useful_exposure | S-RL0.9 | +3.2 [+2.8, +3.5] |
| imp_localized_fp1 | key_exposure | S-RL0.7 | +0.8 [+0.3, +1.3] |
| imp_localized_fp1 | key_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| imp_localized_fp1 | key_exposure | S-R | +0.0 [+0.0, +0.0] |
| imp_localized_fp1 | key_exposure | S-RL0.5 | +9.1 [+7.0, +11.3] |
| imp_localized_fp1 | key_exposure | S-RL0.6 | +2.7 [+1.8, +3.7] |
| imp_localized_fp1 | key_exposure | S-RL0.8 | +0.2 [+0.0, +0.4] |
| imp_localized_fp1 | key_exposure | S-RL0.9 | +0.0 [+0.0, +0.0] |
| imp_localized_fp1 | innocent_useful_exposure | S-RL0.7 | +5.7 [+5.1, +6.4] |
| imp_localized_fp1 | innocent_useful_exposure | S-B1 | +22.4 [+21.1, +23.6] |
| imp_localized_fp1 | innocent_useful_exposure | S-R | -0.0 [-0.1, +0.0] |
| imp_localized_fp1 | innocent_useful_exposure | S-RL0.5 | +13.2 [+11.1, +15.5] |
| imp_localized_fp1 | innocent_useful_exposure | S-RL0.6 | +7.5 [+6.5, +8.5] |
| imp_localized_fp1 | innocent_useful_exposure | S-RL0.8 | +5.4 [+4.8, +6.0] |
| imp_localized_fp1 | innocent_useful_exposure | S-RL0.9 | +5.3 [+4.7, +5.8] |
| imp_localized_fp1 | relay_exposure | S-RL0.7 | +58.3 [+37.5, +79.2] |
| imp_localized_fp1 | relay_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| imp_localized_fp1 | relay_exposure | S-R | +0.0 [+0.0, +0.0] |
| imp_localized_fp1 | relay_exposure | S-RL0.5 | +58.3 [+37.5, +79.2] |
| imp_localized_fp1 | relay_exposure | S-RL0.6 | +58.3 [+37.5, +79.2] |
| imp_localized_fp1 | relay_exposure | S-RL0.8 | +58.3 [+37.5, +79.2] |
| imp_localized_fp1 | relay_exposure | S-RL0.9 | +58.3 [+37.5, +79.2] |
| imp_distributed_fp1 | unaudited_exposure | S-RL0.7 | -78.1 [-87.5, -66.7] |
| imp_distributed_fp1 | unaudited_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| imp_distributed_fp1 | unaudited_exposure | S-R | -76.0 [-85.4, -65.6] |
| imp_distributed_fp1 | unaudited_exposure | S-RL0.5 | -69.8 [-78.1, -60.4] |
| imp_distributed_fp1 | unaudited_exposure | S-RL0.6 | -77.1 [-86.5, -66.7] |
| imp_distributed_fp1 | unaudited_exposure | S-RL0.8 | -78.1 [-87.5, -66.7] |
| imp_distributed_fp1 | unaudited_exposure | S-RL0.9 | -78.1 [-87.5, -66.7] |
| imp_distributed_fp1 | useful_exposure | S-RL0.7 | -21.4 [-22.8, -19.8] |
| imp_distributed_fp1 | useful_exposure | S-B1 | +13.5 [+12.7, +14.2] |
| imp_distributed_fp1 | useful_exposure | S-R | -25.2 [-26.7, -23.3] |
| imp_distributed_fp1 | useful_exposure | S-RL0.5 | -13.1 [-14.9, -11.3] |
| imp_distributed_fp1 | useful_exposure | S-RL0.6 | -19.5 [-20.9, -18.0] |
| imp_distributed_fp1 | useful_exposure | S-RL0.8 | -21.8 [-23.2, -20.2] |
| imp_distributed_fp1 | useful_exposure | S-RL0.9 | -22.0 [-23.4, -20.4] |
| imp_distributed_fp1 | key_exposure | S-RL0.7 | +0.7 [+0.2, +1.4] |
| imp_distributed_fp1 | key_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| imp_distributed_fp1 | key_exposure | S-R | +0.0 [+0.0, +0.0] |
| imp_distributed_fp1 | key_exposure | S-RL0.5 | +9.0 [+5.7, +12.4] |
| imp_distributed_fp1 | key_exposure | S-RL0.6 | +2.8 [+1.4, +4.6] |
| imp_distributed_fp1 | key_exposure | S-RL0.8 | +0.0 [+0.0, +0.0] |
| imp_distributed_fp1 | key_exposure | S-RL0.9 | +0.0 [+0.0, +0.0] |
| imp_distributed_fp1 | innocent_useful_exposure | S-RL0.7 | +5.8 [+5.1, +6.4] |
| imp_distributed_fp1 | innocent_useful_exposure | S-B1 | +22.5 [+21.2, +23.6] |
| imp_distributed_fp1 | innocent_useful_exposure | S-R | +0.0 [+0.0, +0.0] |
| imp_distributed_fp1 | innocent_useful_exposure | S-RL0.5 | +13.3 [+11.1, +15.6] |
| imp_distributed_fp1 | innocent_useful_exposure | S-RL0.6 | +7.5 [+6.5, +8.5] |
| imp_distributed_fp1 | innocent_useful_exposure | S-RL0.8 | +5.5 [+4.9, +6.1] |
| imp_distributed_fp1 | innocent_useful_exposure | S-RL0.9 | +5.3 [+4.8, +5.8] |
| imp_distributed_fp1 | relay_exposure | S-RL0.7 | +58.3 [+37.5, +79.2] |
| imp_distributed_fp1 | relay_exposure | S-B1 | +0.0 [+0.0, +0.0] |
| imp_distributed_fp1 | relay_exposure | S-R | +0.0 [+0.0, +0.0] |
| imp_distributed_fp1 | relay_exposure | S-RL0.5 | +58.3 [+37.5, +79.2] |
| imp_distributed_fp1 | relay_exposure | S-RL0.6 | +58.3 [+37.5, +79.2] |
| imp_distributed_fp1 | relay_exposure | S-RL0.8 | +58.3 [+37.5, +79.2] |
| imp_distributed_fp1 | relay_exposure | S-RL0.9 | +58.3 [+37.5, +79.2] |
