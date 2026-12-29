# F2 retrieval rows (release copy)

`f2_retrieval_rows.jsonl.gz` (28.9 MB, 514,500 rows, sha256 `e6b7aabaf422c810e5cb33afc6f17d3880247b64ce60b0b360bb580ca815fa49`) holds every F2 retrieval row
from the 240 `runs/retrieval/part*/T*/*/queries.sqlite` files (786 MB of raw run folders, kept locally).
Each line: `job` (group/budget/policy folder), `body` (the outcome exactly as saved) and `hash`
(the stored digest), in the order the frozen reader uses.

- `export_rows.py`: makes the file from the raw run folders (read-only).
- `recompute_from_rows.py`: reruns the frozen `f2.analyse` on the file, checks every row's hash,
  and compares the result with `runs/analysis.json`.

Checked on 2026-12-29 (Linux, venv used for the F2 run): the recomputed analysis is **identical** to
`runs/analysis.json`. Run from the repo root:

    python -I revision/confirmation_f2/rows_release/recompute_from_rows.py \
        revision/confirmation_f2/rows_release/f2_retrieval_rows.jsonl.gz \
        revision/confirmation_f2/runs/bundle revision/confirmation_f2/runs/analysis.json

`runs/answer_metrics.json` comes from `runs/answers/` (in git) via `f2_answer_metrics.py`.
Not included: memory stores (`runs/stage1/stores`, 367 MB), detector verdict caches and session caches;
they are inputs to retrieval, not to the analysis.
