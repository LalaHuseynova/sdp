# F2: how to run it (handoff to Lala)

*26 Dec 2026. Branch `f2-confirmation-20261226`, based on `protocol-v2-option-b-freeze` (0927d07). This branch only
adds `revision/confirmation_f2/`; nothing under `scripts/` or `src/` changes. Read `F2_PROTOCOL_v3.md` (the design)
and `DRYRUN_REPORT.md` (the free checks already done) first.*

Run everything from the SAFE-Mem repo root with:

```
export PYTHONHASHSEED=0 PYTHONPATH=src:scripts HF_HUB_OFFLINE=1
F=revision/confirmation_f2
R=$F/runs
```

`f2.py` refuses to overwrite an existing output, so every step writes a new path.

## Step 1: free, needs your private MPBench data (`research_data/mpbench_recovery_v1_20261029/`)

```
python -m pytest -q $F/test_f2.py                          # expect 20 passed
python $F/f2.py plan  --out $R/plan.json                   # supply per domain; 20 groups must fit (else n = 16)
python $F/f2.py build --out $R/bundle                      # add --n 16 only if plan says 20 do not fit
python $F/f2.py independence --bundle $R/bundle --out $R/independence.json
python $F/f2.py power --out $R/power.json
```

If `independence.json` reports `"ok": false`, rebuild with the report as the exclusion list, then check again:

```
python $F/f2.py build --out $R/bundle_2 --exclude $R/independence.json
python $F/f2.py independence --bundle $R/bundle_2 --out $R/independence_2.json
```

None of these read any outcome. Please send `plan.json` and the final independence report.

## Step 2: freeze (free)

```
python $F/f2.py freeze --out $F/freeze --bundle $R/bundle      # prints the manifest SHA-256
```

Commit and push `$F/freeze/` and the bundle manifest before any paid call. The owner then writes the approval.

## Step 3: owner approval (the owner writes this file, not us)

`$F/approval.json`:

```json
{"approved_by": "owner", "study": "F2",
 "protocol_v3_manifest_sha256": "<SHA-256 printed by freeze>",
 "caps_usd": {"v3_stage1": "0.60", "v3_published_amemguard": "1.20", "v2_stage3": "0.45"},
 "total_cap_usd": "2.55"}
```

The code checks the manifest hash, each stage cap against the protocol caps and the total cap of $2.55.

## Step 4: paid and free runs (only after the approval file exists)

```
python $F/f2.py stage1    --bundle $R/bundle --out $R/stage1 --approval $F/approval.json        # cap $0.60
python $F/f2.py detectors --bundle $R/bundle --stage1 $R/stage1 --out $R/verdicts --approval $F/approval.json   # cap $1.20
# retrieval: free, about 4.5 h per group; one call per group id in $R/bundle/manifest.json (4 in parallel is fine)
python $F/f2.py retrieval --bundle $R/bundle --stage1 $R/stage1 --verdicts $R/verdicts --group <G-id> --out $R/retrieval
python $F/f2.py answers   --bundle $R/bundle --stage1 $R/stage1 --out $R/answers --approval $F/approval.json      # cap $0.45
python $F/f2.py analyse   --rows $R/retrieval --bundle $R/bundle --out $R/analysis.json        # run once
```

Stop rules (protocol section 8): a failed paid call is logged and never re-run; if a cap is reached the run stops
and we report what exists. The analysis runs once, and its result is reported whatever it shows.

## What changed after the dry run

- The owner moved P3 to the secondary list (its power can be below 0.7). The confirmatory family is P1, P2, P4
  (`f2.FAMILY`). P3 is reported with an unadjusted p-value and is never called confirmed.
- `dryrun/` holds the free checks on development groups only (no fresh data was used).
