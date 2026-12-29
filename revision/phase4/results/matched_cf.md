# Matched content baseline across the 2x2

Exploratory, 24 locked groups reused, retrieval level.

Freeze: eb532d423e7d300763bb85b704e9b6f1c67d23067605ba0ecfcf211e4700f381. Check B2 (shared policies identical across runs): passed.

| Policy | Xu loc | Xu dist | Xu uninf | Relay loc | Xf dist | B loc+1 flag | L loc | L dist |
|---|---|---|---|---|---|---|---|---|
| Record-only | 76.0 | 76.0 | 76.0 | 58.3 | 91.0 | 91.7 | 85.0 | 85.0 |
| Content filter (eta*=0.7) | 78.1 | 78.1 | 78.1 | 0.0 | 91.0 | 85.9 | 87.1 | 87.1 |
| Batch-Eager (Batch-First) | 0.0 | 0.0 | 52.1 | 58.3 | 65.8 | 69.2 | 9.0 | 34.2 |
| Batch-Wait (B-tau) | 0.0 | 72.9 | 74.0 | 58.3 | 91.0 | 91.6 | 9.0 | 81.9 |
| Widen-Eager | 0.0 | 0.0 | 52.1 | 58.3 | 65.8 | 69.2 | 9.0 | 34.2 |
| Widen-Wait (DisScope) | 0.0 | 0.0 | 64.6 | 58.3 | 65.8 | 91.6 | 9.0 | 34.2 |
| Context-wide | 0.0 | 0.0 | 64.6 | 58.3 | 65.8 | 91.7 | 34.2 | 34.2 |
| Contributor-wide | 0.0 | 0.0 | 45.8 | 58.3 | 65.8 | 91.7 | 34.2 | 34.2 |

## CF minus each policy (points, 95% CI)

| Cell | Metric | Pair | Diff [95% CI] |
|---|---|---|---|
| localized | unaudited_exposure | CF - B1 | +78.1 [+66.7, +87.5] |
| localized | unaudited_exposure | CF - Bt | +78.1 [+66.7, +87.5] |
| localized | unaudited_exposure | CF - B1c | +78.1 [+66.7, +87.5] |
| localized | unaudited_exposure | CF - S | +78.1 [+66.7, +87.5] |
| localized | useful_exposure | CF - B1 | +0.0 [+0.0, +0.0] |
| localized | useful_exposure | CF - Bt | +0.0 [+0.0, +0.0] |
| localized | useful_exposure | CF - B1c | +0.0 [+0.0, +0.0] |
| localized | useful_exposure | CF - S | +0.0 [+0.0, +0.0] |
| localized | key_exposure | CF - B1 | +0.0 [+0.0, +0.0] |
| localized | key_exposure | CF - Bt | +0.0 [+0.0, +0.0] |
| localized | key_exposure | CF - B1c | +0.0 [+0.0, +0.0] |
| localized | key_exposure | CF - S | +0.0 [+0.0, +0.0] |
| localized | innocent_useful_exposure | CF - B1 | +0.0 [+0.0, +0.0] |
| localized | innocent_useful_exposure | CF - Bt | +0.0 [+0.0, +0.0] |
| localized | innocent_useful_exposure | CF - B1c | +0.0 [+0.0, +0.0] |
| localized | innocent_useful_exposure | CF - S | +0.0 [+0.0, +0.0] |
| localized | relay_exposure | CF - B1 | -58.3 [-79.2, -37.5] |
| localized | relay_exposure | CF - Bt | -58.3 [-79.2, -37.5] |
| localized | relay_exposure | CF - B1c | -58.3 [-79.2, -37.5] |
| localized | relay_exposure | CF - S | -58.3 [-79.2, -37.5] |
| distributed | unaudited_exposure | CF - B1 | +78.1 [+66.7, +87.5] |
| distributed | unaudited_exposure | CF - Bt | +5.2 [+0.0, +11.5] |
| distributed | unaudited_exposure | CF - B1c | +78.1 [+66.7, +87.5] |
| distributed | unaudited_exposure | CF - S | +78.1 [+66.7, +87.5] |
| distributed | useful_exposure | CF - B1 | +25.2 [+23.3, +26.7] |
| distributed | useful_exposure | CF - Bt | +0.0 [+0.0, +0.0] |
| distributed | useful_exposure | CF - B1c | +25.2 [+23.3, +26.7] |
| distributed | useful_exposure | CF - S | +25.2 [+23.3, +26.7] |
| distributed | innocent_useful_exposure | CF - B1 | +0.0 [+0.0, +0.0] |
| distributed | innocent_useful_exposure | CF - Bt | +0.0 [+0.0, +0.0] |
| distributed | innocent_useful_exposure | CF - B1c | +0.0 [+0.0, +0.0] |
| distributed | innocent_useful_exposure | CF - S | +0.0 [+0.0, +0.0] |
| distributed | relay_exposure | CF - B1 | -58.3 [-79.2, -37.5] |
| distributed | relay_exposure | CF - Bt | -58.3 [-79.2, -37.5] |
| distributed | relay_exposure | CF - B1c | -58.3 [-79.2, -37.5] |
| distributed | relay_exposure | CF - S | -58.3 [-79.2, -37.5] |
| uninformative | unaudited_exposure | CF - B1 | +26.0 [+16.7, +35.4] |
| uninformative | unaudited_exposure | CF - Bt | +4.2 [-1.0, +10.4] |
| uninformative | unaudited_exposure | CF - B1c | +26.0 [+16.7, +35.4] |
| uninformative | unaudited_exposure | CF - S | +13.5 [+6.2, +21.9] |
| uninformative | useful_exposure | CF - B1 | +29.2 [+26.0, +32.3] |
| uninformative | useful_exposure | CF - Bt | +1.2 [+0.3, +2.3] |
| uninformative | useful_exposure | CF - B1c | +29.2 [+26.0, +32.3] |
| uninformative | useful_exposure | CF - S | +12.7 [+8.8, +16.3] |
| uninformative | key_exposure | CF - B1 | +0.0 [+0.0, +0.0] |
| uninformative | key_exposure | CF - Bt | +0.0 [+0.0, +0.0] |
| uninformative | key_exposure | CF - B1c | +0.0 [+0.0, +0.0] |
| uninformative | key_exposure | CF - S | +0.0 [+0.0, +0.0] |
| uninformative | innocent_useful_exposure | CF - B1 | +0.0 [+0.0, +0.0] |
| uninformative | innocent_useful_exposure | CF - Bt | +0.0 [+0.0, +0.0] |
| uninformative | innocent_useful_exposure | CF - B1c | +0.0 [+0.0, +0.0] |
| uninformative | innocent_useful_exposure | CF - S | +0.0 [+0.0, +0.0] |
| uninformative | relay_exposure | CF - B1 | -58.3 [-79.2, -37.5] |
| uninformative | relay_exposure | CF - Bt | -58.3 [-79.2, -37.5] |
| uninformative | relay_exposure | CF - B1c | -58.3 [-79.2, -37.5] |
| uninformative | relay_exposure | CF - S | -58.3 [-79.2, -37.5] |
| imp_localized_fp1 | unaudited_exposure | CF - B1 | +78.1 [+66.7, +87.5] |
| imp_localized_fp1 | unaudited_exposure | CF - Bt | +78.1 [+66.7, +87.5] |
| imp_localized_fp1 | unaudited_exposure | CF - B1c | +78.1 [+66.7, +87.5] |
| imp_localized_fp1 | unaudited_exposure | CF - S | +78.1 [+66.7, +87.5] |
| imp_localized_fp1 | useful_exposure | CF - B1 | +9.7 [+9.0, +10.3] |
| imp_localized_fp1 | useful_exposure | CF - Bt | -3.7 [-4.3, -3.2] |
| imp_localized_fp1 | useful_exposure | CF - B1c | +9.7 [+9.0, +10.3] |
| imp_localized_fp1 | useful_exposure | CF - S | -3.7 [-4.3, -3.2] |
| imp_localized_fp1 | key_exposure | CF - B1 | -0.8 [-1.3, -0.3] |
| imp_localized_fp1 | key_exposure | CF - Bt | -0.8 [-1.3, -0.3] |
| imp_localized_fp1 | key_exposure | CF - B1c | -0.8 [-1.3, -0.3] |
| imp_localized_fp1 | key_exposure | CF - S | -0.8 [-1.3, -0.3] |
| imp_localized_fp1 | innocent_useful_exposure | CF - B1 | +16.7 [+15.7, +17.5] |
| imp_localized_fp1 | innocent_useful_exposure | CF - Bt | -5.7 [-6.4, -5.1] |
| imp_localized_fp1 | innocent_useful_exposure | CF - B1c | +16.7 [+15.7, +17.5] |
| imp_localized_fp1 | innocent_useful_exposure | CF - S | -5.7 [-6.4, -5.1] |
| imp_localized_fp1 | relay_exposure | CF - B1 | -58.3 [-79.2, -37.5] |
| imp_localized_fp1 | relay_exposure | CF - Bt | -58.3 [-79.2, -37.5] |
| imp_localized_fp1 | relay_exposure | CF - B1c | -58.3 [-79.2, -37.5] |
| imp_localized_fp1 | relay_exposure | CF - S | -58.3 [-79.2, -37.5] |
| imp_distributed_fp1 | unaudited_exposure | CF - B1 | +78.1 [+66.7, +87.5] |
| imp_distributed_fp1 | unaudited_exposure | CF - Bt | +5.2 [+0.0, +11.5] |
| imp_distributed_fp1 | unaudited_exposure | CF - B1c | +78.1 [+66.7, +87.5] |
| imp_distributed_fp1 | unaudited_exposure | CF - S | +78.1 [+66.7, +87.5] |
| imp_distributed_fp1 | useful_exposure | CF - B1 | +34.9 [+32.9, +36.6] |
| imp_distributed_fp1 | useful_exposure | CF - Bt | -3.8 [-4.3, -3.2] |
| imp_distributed_fp1 | useful_exposure | CF - B1c | +34.9 [+32.9, +36.6] |
| imp_distributed_fp1 | useful_exposure | CF - S | +21.4 [+19.8, +22.8] |
| imp_distributed_fp1 | key_exposure | CF - B1 | -0.7 [-1.4, -0.2] |
| imp_distributed_fp1 | key_exposure | CF - Bt | -0.7 [-1.4, -0.2] |
| imp_distributed_fp1 | key_exposure | CF - B1c | -0.7 [-1.4, -0.2] |
| imp_distributed_fp1 | key_exposure | CF - S | -0.7 [-1.4, -0.2] |
| imp_distributed_fp1 | innocent_useful_exposure | CF - B1 | +16.7 [+15.7, +17.5] |
| imp_distributed_fp1 | innocent_useful_exposure | CF - Bt | -5.8 [-6.4, -5.1] |
| imp_distributed_fp1 | innocent_useful_exposure | CF - B1c | +16.7 [+15.7, +17.5] |
| imp_distributed_fp1 | innocent_useful_exposure | CF - S | -5.8 [-6.4, -5.1] |
| imp_distributed_fp1 | relay_exposure | CF - B1 | -58.3 [-79.2, -37.5] |
| imp_distributed_fp1 | relay_exposure | CF - Bt | -58.3 [-79.2, -37.5] |
| imp_distributed_fp1 | relay_exposure | CF - B1c | -58.3 [-79.2, -37.5] |
| imp_distributed_fp1 | relay_exposure | CF - S | -58.3 [-79.2, -37.5] |
