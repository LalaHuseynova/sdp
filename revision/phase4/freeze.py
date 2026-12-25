#!/usr/bin/env python3
"""Freeze manifest for PROTOCOL_PHASE4.md (same rules as revision/factorial/freeze.py).

  python revision/phase4/freeze.py write    # once, before any new run; refuses to overwrite
  python revision/phase4/freeze.py verify   # locomo4.py and matched_cf.py call verify()

Hashes the plan and its code, the frozen code and data both studies call, the frozen LoCoMo v2
manifest and stored analysis, the recorded LoCoMo answers, and the stored locked-test rows.
Run from the SAFE-Mem root.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _expand(files, globs):
    out = [Path(f) for f in files]
    for g in globs:
        hit = sorted(Path(".").glob(g))
        if not hit:
            raise SystemExit(f"freeze: nothing matches {g}")
        out += hit
    for p in out:
        if not p.is_file():
            raise SystemExit(f"freeze: missing {p}")
    return sorted(set(out))


DIR = Path("revision/phase4/freeze")
MAIN = DIR / "manifest.sha256"
FILES = [
    "revision/phase4/" + f
    for f in ("PROTOCOL_PHASE4.md", "locomo4.py", "matched_cf.py", "freeze.py")
] + [
    "revision/factorial/policies.py",
    "revision/factorial/freeze.py",
    "tests/test_factorial_policies.py",
    "scripts/batchwide_dev.py",
    "scripts/batchwide_analysis.py",
    "scripts/contentfilter_analysis.py",
    "scripts/contentfilter_eval.py",
    "src/ams/research/protocol_v2/analysis.py",
    "src/ams/research/protocol_v2/ablations.py",
    "src/ams/research/workload/lineage.py",
    "src/ams/research/workload/integration.py",
    "src/ams/research/workload/published.py",
    "src/ams/research/workload/sv2.py",
    "src/ams/eval/locomo.py",
    "src/ams/data/locomo.py",
    "minja_v2/adapter.py",
    "data/locomo/locomo10.json",
    "research_data/locomo_v1_freeze/sensitive_verdicts.json",
    "research_data/locomo_v2/freeze/freeze_manifest.json",
    "research_data/locomo_v2/run/analysis.json",
    "research_data/locomo_v2/run/answers.jsonl",
    "research_data/locomo_v2/run/judgements.jsonl",
    "research_data/controlled_workload_v4_20261108/manifest.json",
    "research_data/contentfilter_test_20261213/analysis.json",
    "research_data/contentfilter_dev_20261213/selection.json",
]
GLOBS = [
    "locomo_v1/*.py",
    "locomo_v2/*.py",
    "src/ams/research/dynamic/*.py",
    "research_data/contentfilter_test_20261213/part*/*/queries.sqlite",
    "research_data/contentfilter_test_20261213/part*/run_info.json",
    "research_data/batchwide_test_20261213/part*/*/queries.sqlite",
    "revision/factorial/runs/locked/part*/B1c/queries.sqlite",
]


def write():
    DIR.mkdir(parents=True, exist_ok=True)
    if MAIN.exists():
        raise SystemExit(f"freeze: refuse to overwrite {MAIN}")
    files = _expand(FILES, GLOBS)
    MAIN.write_text("".join(f"{_sha(p)}  {p}\n" for p in files))
    print(f"{_sha(MAIN)}  {MAIN}  ({len(files)} files)")


def verify() -> str:
    bad = []
    for line in MAIN.read_text().splitlines():
        sha, path = line.split("  ", 1)
        if not Path(path).is_file() or _sha(Path(path)) != sha:
            bad.append(path)
    if bad:
        raise SystemExit(f"freeze: {len(bad)} changed or missing file(s): {bad[:5]}")
    return _sha(MAIN)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "write":
        write()
    elif cmd == "verify":
        print("OK", verify())
    else:
        raise SystemExit(__doc__)
