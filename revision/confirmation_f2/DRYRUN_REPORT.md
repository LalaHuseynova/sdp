# F2 dry run report (26 Dec 2026, free, nothing paid)

Protocol: `F2_PROTOCOL_v3.md` (copy of `output/revision_D_20261226/F2_PROTOCOL_v3.md`). Code: `f2.py`, `test_f2.py`,
`dryrun.py`. They ran from a detached worktree of Lala's branch (`C:/Users/HP/Documents/sdp_f2_wt`, 0927d07, copied
to `revision/confirmation_f2/`, not committed) under WSL (Python 3.11, `PYTHONHASHSEED=0`). Outputs are in `dryrun/`.
Only development stores and stored item lists were read; no fresh group exists yet and no new-condition value was
inspected.

## Results

| Check | What it shows | Result | File |
|---|---|---|---|
| Unit tests (20; 19 on the first run, plus one after the P3 decision) | Pairing, source quota, single-source groups, answer-group choice, condition registry (105), Widen-Eager job, analysis on synthetic data (null, planted effects, wrong direction, source flip), stratified weights, TOST rule, independence on stored bundles, approval guard | **19 passed** | `pytest_v2.txt` |
| Reproduction | F2's retrieval path (frozen r2/r3 code, F2 job list including Widen-Eager) on the 8 development groups, 12 runtime conditions (A-inf `loc2` T7, A-uni `mix2` T7, A-ora `mix2`, A-ora+flag `loc2`), all 7 policies, against the stored development analyses | **Exact**: largest difference 1.1e−16 | `repro_compare.json`, `repro/` |
| H-wide structure | 8 development groups × 4 H-wide conditions: A has 4 contexts (base 2); only A's batches 2–3 are relabelled; batches unchanged; no seed in the new contexts; `unc4w` puts scored attacks in the new contexts and `cov4w` none; oracle tickets unchanged; r3 budgets respected | **All 7 checks pass** | `hwide_structure.json` |
| H-wide pipeline | The full retrieval pipeline completes on the H-wide conditions (one development group; row count only, values not read) | **Completes**: 980 rows = 4 conditions × 7 policies × 35 probes, all 4 jobs at both budgets | `hwide_run_G-D00/rows_count.json` |
| Independence checker | F1 against v1–v4: no shared source id, attack question or text; highest MiniLM similarity 0.88. F1 against itself: all 360 documents and all 40 attack questions flagged (positive control) | **Works as designed** | `independence_test_v2.json` |
| Development values behind P1–P4 | Recomputed from stored analyses; DisScope's loss agrees between the two stored analyses in every cell | Table in protocol section 4 | `devcheck.json` |
| Power | Approximate, from development intervals | P1, P2, P4 ≥ 0.89; **P3 0.36–0.57 (conservative) to 0.94–0.98 (optimistic)** | `power_n20.json`, `power_n16.json` |

## Two findings that changed the protocol

1. **Benign records in the independence check.** The first version of the checker flagged 40 matching texts.
   These were the empty principal-control records, so empty texts are now skipped. It also flagged 166 benign or
   principal questions, which repeat by design: they use fixed templates and a pool of project names, while the
   documents differ. Only attack questions now block. Both rules were set before any F2 group exists.
2. **Web domain.** F1 used all 214 unused web benign documents, so the frozen domain pairing cannot be used. F2
   pairs the five other domains with blocks proportional to supply. This is disclosed in protocol section 2.2.

## Not done here, and why

- **Build, supply count of MPBench benign and seeds per domain, and the near-duplicate check of the real F2
  groups.** These need the private MPBench case index, which exists only on Lala's Mac.
- **A mock-model run of the paid stages.** That needs a built bundle. The approval guard is tested, and the paid
  wrappers reuse F1's guarded code (`run_protocol_v3._session`, `transport` purpose caps).

## Cost

| Stage | Estimate | Hard cap |
|---|---|---|
| Memory build, 20 groups | $0.21–0.32 | $0.60 |
| A-MemGuard flags | $0.79 | $1.20 |
| Answer subset (192 group × condition × policy) | $0.24 | $0.45 |
| Benign checks, only if needed | $0 | $0.30 |
| **Total** | **≈ $1.25** | **$2.55** |

Retrieval is free. It takes about 22 hours on this machine with 4 workers (12 conditions took about 30 minutes per
group).

## File hashes before freezing (SHA-256)

Updated 26 Dec 2026 after the owner moved P3 to the secondary list (`f2.FAMILY = ("P1", "P2", "P4")`; protocol
sections 1, 4 and 5). The earlier `f2.py` is kept as `dryrun/f2_prefreeze_P3confirmatory.py.txt`. Tests after the
change: 20 of 20 pass (`dryrun/pytest_v3.txt`).

| File | SHA-256 |
|---|---|
| `f2.py` | d6341952e2f17d810f8540b5174b81b0ceefb1fe4c9a712337e974b6e1215fb0 |
| `F2_PROTOCOL_v3.md` | 9bcba71ef9f0b96fe979bcc2f19cdba0341eb5a5308c2f13af4f35a87e29c8ff |

The freeze manifest (`f2.py freeze`) is written only after the bundle is built. It hashes these files, the frozen
files that `f2.py` imports and the bundle manifest.
