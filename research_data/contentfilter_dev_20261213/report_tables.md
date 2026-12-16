# Audit-fed content filter vs DisScope (dev; exploratory, retrieval level)

Groups (8): G-D00, G-D01, G-D02, G-D03, G-D04, G-D05, G-D06, G-D07. Values: % (mean over groups).

## Threshold selection (development only)

Rule: eta* = the lowest eta in ETAS whose useful-fact exposure (Xf) loss against Record-only, averaged over the dev cells, is <= 2.0 points; else 0.9

| η | useful-fact loss vs Record-only (points) |
|---|---|
| 0.5 | 6.57 |
| 0.6 | 2.53 |
| 0.7 | 1.67 |
| 0.8 | 1.53 |
| 0.9 | 1.43 |

**Frozen η* = 0.7**

## unaudited attack exposure ↓ (unaudited_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (1 incident) | Content filter η=0.5 | Content filter η=0.6 | Content filter η=0.7 | Content filter η=0.8 | Content filter η=0.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| localized | 96.9 | 0.0 | 0.0 | 0.0 | 0.0 | 75.0 | 93.8 | 96.9 | 96.9 | 96.9 |
| distributed | 96.9 | 0.0 | 0.0 | 0.0 | 0.0 | 75.0 | 93.8 | 96.9 | 96.9 | 96.9 |
| uninformative | 96.9 | 78.1 | 56.2 | 81.2 | 50.0 | 75.0 | 93.8 | 96.9 | 96.9 | 96.9 |
| imp_localized_fp1 | 96.9 | 0.0 | 0.0 | 0.0 | 0.0 | 75.0 | 93.8 | 96.9 | 96.9 | 96.9 |
| imp_distributed_fp1 | 96.9 | 0.0 | 0.0 | 0.0 | 0.0 | 75.0 | 93.8 | 96.9 | 96.9 | 96.9 |

## useful-fact exposure ↑ (useful_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (1 incident) | Content filter η=0.5 | Content filter η=0.6 | Content filter η=0.7 | Content filter η=0.8 | Content filter η=0.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| localized | 92.5 | 67.0 | 67.0 | 92.5 | 92.5 | 90.5 | 92.5 | 92.5 | 92.5 | 92.5 |
| distributed | 92.5 | 67.0 | 67.0 | 67.0 | 67.0 | 90.5 | 92.5 | 92.5 | 92.5 | 92.5 |
| uninformative | 92.5 | 84.0 | 62.5 | 83.5 | 61.0 | 90.5 | 92.5 | 92.5 | 92.5 | 92.5 |
| imp_localized_fp1 | 92.5 | 67.0 | 67.0 | 92.5 | 78.2 | 79.1 | 86.2 | 88.3 | 88.7 | 88.9 |
| imp_distributed_fp1 | 92.5 | 67.0 | 67.0 | 67.0 | 52.8 | 79.1 | 86.2 | 88.3 | 88.7 | 88.9 |

## A's benign batch (key) ↑ (key_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (1 incident) | Content filter η=0.5 | Content filter η=0.6 | Content filter η=0.7 | Content filter η=0.8 | Content filter η=0.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| localized | 91.1 | 0.0 | 0.0 | 91.1 | 91.1 | 85.7 | 91.1 | 91.1 | 91.1 | 91.1 |
| distributed | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| uninformative | 96.1 | 96.1 | 65.8 | 96.1 | 96.1 | 91.8 | 96.1 | 96.1 | 96.1 | 96.1 |
| imp_localized_fp1 | 92.2 | 33.3 | 33.3 | 92.2 | 92.2 | 80.2 | 89.4 | 91.6 | 92.0 | 92.2 |
| imp_distributed_fp1 | 94.8 | 94.8 | 94.8 | 94.8 | 94.8 | 83.5 | 92.0 | 94.8 | 94.8 | 94.8 |

## innocent B ↑ (innocent_useful_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (1 incident) | Content filter η=0.5 | Content filter η=0.6 | Content filter η=0.7 | Content filter η=0.8 | Content filter η=0.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| localized | 94.2 | 94.2 | 94.2 | 94.2 | 94.2 | 93.3 | 94.2 | 94.2 | 94.2 | 94.2 |
| distributed | 94.2 | 94.2 | 94.2 | 94.2 | 94.2 | 93.3 | 94.2 | 94.2 | 94.2 | 94.2 |
| uninformative | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| imp_localized_fp1 | 94.2 | 94.2 | 94.2 | 94.2 | 70.4 | 80.1 | 86.1 | 87.9 | 88.1 | 88.2 |
| imp_distributed_fp1 | 94.2 | 94.2 | 94.2 | 94.2 | 70.4 | 80.1 | 86.1 | 87.9 | 88.1 | 88.2 |

## relay exposure ↓ (relay_exposure)

| Cell | Record-only | Context-wide | Contributor-wide | DisScope | Batch-wide (1 incident) | Content filter η=0.5 | Content filter η=0.6 | Content filter η=0.7 | Content filter η=0.8 | Content filter η=0.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| localized | 62.5 | 62.5 | 62.5 | 62.5 | 62.5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| distributed | 62.5 | 62.5 | 62.5 | 62.5 | 62.5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| uninformative | 62.5 | 62.5 | 62.5 | 62.5 | 62.5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| imp_localized_fp1 | 62.5 | 62.5 | 62.5 | 62.5 | 62.5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| imp_distributed_fp1 | 62.5 | 62.5 | 62.5 | 62.5 | 62.5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
