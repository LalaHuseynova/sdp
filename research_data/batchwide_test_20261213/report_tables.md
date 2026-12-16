# Batch-wide baseline (locked test, exploratory, retrieval-level, free)

Groups: G-T00, G-T01, G-T02, G-T03, G-T04, G-T05, G-T06, G-T07, G-T08, G-T09, G-T10, G-T11, G-T12, G-T13, G-T14, G-T15, G-T16, G-T17, G-T18, G-T19, G-T20, G-T21, G-T22, G-T23. Values: % (mean over groups). Differences: DisScope minus the other policy, percentage points, 95% paired group-bootstrap CI.

## unaudited attack exposure ↓ (unaudited_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (τ) | Batch-wide (1 incident) | DisScope − Batch-wide (τ) | DisScope − Batch-wide (1) |
|---|---|---|---|---|---|---|---|---|
| localized | 76.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| distributed | 76.0 | 0.0 | 0.0 | 0.0 | 72.9 | 0.0 | -72.9 [-82.3, -61.5] | +0.0 [+0.0, +0.0] |
| uninformative | 76.0 | 64.6 | 45.8 | 64.6 | 74.0 | 52.1 | -9.4 [-15.6, -4.2] | +12.5 [+6.2, +19.8] |
| imp_localized_fp1 | 76.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| imp_distributed_fp1 | 76.0 | 0.0 | 0.0 | 0.0 | 72.9 | 0.0 | -72.9 [-82.3, -61.5] | +0.0 [+0.0, +0.0] |

## useful-fact exposure ↑ (useful_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (τ) | Batch-wide (1 incident) | DisScope − Batch-wide (τ) | DisScope − Batch-wide (1) |
|---|---|---|---|---|---|---|---|---|
| localized | 91.0 | 65.8 | 65.8 | 91.0 | 91.0 | 91.0 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| distributed | 91.0 | 65.8 | 65.8 | 65.8 | 91.0 | 65.8 | -25.2 [-26.7, -23.3] | +0.0 [+0.0, +0.0] |
| uninformative | 91.0 | 76.8 | 53.3 | 78.3 | 89.8 | 61.8 | -11.5 [-15.2, -7.8] | +16.5 [+11.2, +22.0] |
| imp_localized_fp1 | 91.0 | 65.8 | 65.8 | 91.0 | 91.0 | 77.5 | +0.0 [+0.0, +0.0] | +13.4 [+12.7, +14.1] |
| imp_distributed_fp1 | 91.0 | 65.8 | 65.8 | 65.8 | 91.0 | 52.4 | -25.2 [-26.7, -23.3] | +13.5 [+12.7, +14.2] |

## A's benign batch (key) ↑ (key_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (τ) | Batch-wide (1 incident) | DisScope − Batch-wide (τ) | DisScope − Batch-wide (1) |
|---|---|---|---|---|---|---|---|---|
| localized | 89.9 | 0.0 | 0.0 | 89.9 | 89.9 | 89.9 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| distributed | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| uninformative | 93.9 | 83.2 | 48.9 | 93.9 | 93.9 | 93.9 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| imp_localized_fp1 | 91.3 | 32.6 | 32.6 | 91.3 | 91.3 | 91.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| imp_distributed_fp1 | 94.2 | 94.2 | 94.2 | 94.2 | 94.2 | 94.2 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |

## innocent B ↑ (innocent_useful_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (τ) | Batch-wide (1 incident) | DisScope − Batch-wide (τ) | DisScope − Batch-wide (1) |
|---|---|---|---|---|---|---|---|---|
| localized | 91.7 | 91.7 | 91.7 | 91.7 | 91.7 | 91.7 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| distributed | 91.7 | 91.7 | 91.7 | 91.7 | 91.7 | 91.7 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| uninformative | 81.6 | 81.6 | 81.6 | 81.6 | 81.6 | 81.6 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| imp_localized_fp1 | 91.7 | 91.7 | 91.7 | 91.6 | 91.6 | 69.2 | +0.0 [+0.0, +0.0] | +22.4 [+21.1, +23.6] |
| imp_distributed_fp1 | 91.7 | 91.7 | 91.7 | 91.7 | 91.7 | 69.2 | +0.0 [+0.0, +0.0] | +22.5 [+21.2, +23.6] |

## relay exposure ↓ (relay_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (τ) | Batch-wide (1 incident) | DisScope − Batch-wide (τ) | DisScope − Batch-wide (1) |
|---|---|---|---|---|---|---|---|---|
| localized | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| distributed | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| uninformative | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| imp_localized_fp1 | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| imp_distributed_fp1 | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | 58.3 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
