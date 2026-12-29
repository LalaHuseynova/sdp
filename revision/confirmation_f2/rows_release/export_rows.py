"""Export the F2 retrieval rows (runs/retrieval/part*/T*/*/queries.sqlite) to one gzip JSONL file.

Each line keeps the job path, the stored outcome body text exactly as saved and its stored hash, in the
same rowid order the frozen reader (protocol_v2.ablations._journal) uses. Reads only; changes nothing.
Usage: python -I export_rows.py <runs/retrieval> <out.jsonl.gz>
"""
import glob, gzip, json, sqlite3, sys
from pathlib import Path

root, out = Path(sys.argv[1]), Path(sys.argv[2])
n = 0
with gzip.GzipFile(out, "wb", compresslevel=9, mtime=0) as gz:
    for job in sorted(p.parent for p in root.glob("part*/T*/*/queries.sqlite")):
        db = sqlite3.connect(f"file:{job / 'queries.sqlite'}?mode=ro", uri=True)
        for body, h in db.execute("SELECT body,hash FROM outcomes ORDER BY rowid"):
            gz.write((json.dumps({"job": job.relative_to(root).as_posix(), "body": body, "hash": h},
                                 separators=(",", ":")) + "\n").encode("utf-8"))
            n += 1
        db.close()
print(n, "rows written to", out)
