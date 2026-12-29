"""Recompute F2's analysis.json from the exported retrieval rows, with the frozen f2.analyse code.

Replaces only f2.rows (the reader of runs/retrieval/*/queries.sqlite) by a reader of the export; every row's
stored hash is checked as the frozen reader does. Then compares the result with the stored analysis.json.
Usage (from the repo root): python -I revision/confirmation_f2/rows_release/recompute_from_rows.py \
    <retrieval_rows.jsonl.gz> <runs/bundle> <runs/analysis.json>
"""
import gzip, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO / "src"), str(REPO / "scripts"), str(HERE.parent)]
import f2  # noqa: E402
from ams.research.dynamic.models import check, digest  # noqa: E402

rows_gz, bundle, stored = map(Path, sys.argv[1:4])


def rows_from_export(_root=None, pattern=None):
    with gzip.open(rows_gz, "rt", encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            row = json.loads(rec["body"])
            check(digest(row) == rec["hash"], "Saved outcome modified")
            name = rec["job"].rsplit("/", 1)[-1]
            if name in f2.RELABEL:
                row["method"] = f2.RELABEL[name]
            yield row


f2.rows = rows_from_export
new = json.loads(json.dumps(f2.analyse(None, bundle)))
old = json.loads(stored.read_text())
print("identical to stored analysis.json:", new == old)
if new != old:
    sys.exit(1)
