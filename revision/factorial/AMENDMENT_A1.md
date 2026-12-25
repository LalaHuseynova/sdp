# Amendment A1 (25 Dec 2026): prompt folder of the locked stores

**When:** after the first freeze (manifest `505c3ff1f44ab87b4efde7f669f7cb131611ec3722d7c65559b422de41979f6a`).
At that point only the two integrity checks had run, and no Widen-Eager or weight-0 result existed on any locked, F1 or development group:
- `check-dev` passed: 105 rows, 0 mismatches against the stored B1c rows.
- `check-locked` failed before writing any row.

**What failed:** the locked Stage-1 stores record the absolute prompt folder of the machine that built them. That folder does not exist here, so `checkpoint_prompts` could not read the prompt files.

**Change:** `run_retrieval.py::_locked_main` now passes each store through the frozen helper `r2_layouts_dev.local_root`, in memory, before the frozen `checkpoint_prompts`:
- this is the same step that `r2_layouts_dev.run` already applies to the F1 and development runs;
- every prompt file is still checked against its stored hash.

No policy, condition, metric, rule or analysis changed.

**Re-freeze:** the first manifest is kept as `freeze/superseded/manifest_a0.sha256`. The new `freeze/manifest.sha256` also hashes this file.
