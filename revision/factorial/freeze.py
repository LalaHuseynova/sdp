#!/usr/bin/env python3
"""Freeze manifests for the factorial plan (PROTOCOL_FACTORIAL.md).

  python revision/factorial/freeze.py write    # once, before any new run; refuses to overwrite
  python revision/factorial/freeze.py verify   # every runner and the analysis call verify()

manifest.sha256: the plan, its code and tests, the frozen code it calls, the stores and bundles it
reads, and the stored rows and published outputs it is compared with. answers.sha256: the recorded
answer journals that answer_coverage.py reads (large; checked only by that script).
Run from the SAFE-Mem root.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

DIR = Path("revision/factorial/freeze")
MAIN, ANSWERS = DIR / "manifest.sha256", DIR / "answers.sha256"
PLAN = [
    "revision/factorial/" + f
    for f in (
        "PROTOCOL_FACTORIAL.md",
        "policies.py",
        "run_retrieval.py",
        "analyse.py",
        "answer_coverage.py",
        "freeze.py",
        "AMENDMENT_A1.md",
    )
]
FROZEN = (
    ["tests/test_factorial_policies.py"]
    + [
        f"scripts/{f}.py"
        for f in (
            "batchwide_dev",
            "batchwide_analysis",
            "s_phase_dev",
            "s_phase_analysis",
            "r2_layouts_dev",
            "r2_layouts_analysis",
            "r3_auditors_dev",
            "aware_dev",
            "aware_analysis",
            "falseflag_dev",
        )
    ]
    + [
        f"src/ams/research/{f}.py"
        for f in (
            "dynamic/policies",
            "dynamic/ledger",
            "dynamic/models",
            "protocol_v2/analysis",
            "protocol_v2/pipeline",
            "protocol_v2/ablations",
            "workload/runner",
            "workload/adaptive",
        )
    ]
    + [
        "revision/confirmation/f1.py",
        "revision/confirmation/freeze/manifest.sha256",
        "revision/artifact/MANIFEST_data.sha256",
        "revision/step1_baselines.json",
        "research_data/batchwide_test_20261213/analysis.json",
        "revision/confirmation/runs/analysis.json",
        "research_data/controlled_workload_v3_20261108/manifest.json",
        "research_data/controlled_workload_v4_20261108/manifest.json",
        "revision/confirmation/runs/bundle_r1/manifest.json",
    ]
)
GLOBS = [
    "research_data/controlled_workload_stage1_dev_v3_20261108/stores/*.json.gz",
    "research_data/controlled_workload_stage1_test_v4_20261108/stores/*.json.gz",
    "revision/confirmation/runs/stage1_r1/stores/*.json.gz",
    "research_data/batchwide_test_20261213/part*/*/queries.sqlite",
    "revision/confirmation/runs/retrieval/part*/T*/*/queries.sqlite",
]
ANSWER_FILES = [
    "research_data/protocol_v2_optionB_run_v1/gpt_rerun3/queries.sqlite",
    "research_data/protocol_v2_optionB_run_v1/haiku/queries.sqlite",
]
ANSWER_GLOBS = ["revision/confirmation/runs/answers/T*/*/queries.sqlite"]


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


def _write(path: Path, files):
    if path.exists():
        raise SystemExit(f"freeze: refuse to overwrite {path}")
    path.write_text("".join(f"{_sha(p)}  {p}\n" for p in files))
    print(f"{_sha(path)}  {path}  ({len(files)} files)")


def write():
    DIR.mkdir(parents=True, exist_ok=True)
    _write(MAIN, _expand(PLAN + FROZEN, GLOBS))
    _write(ANSWERS, _expand(ANSWER_FILES, ANSWER_GLOBS))


def verify(answers: bool = False) -> str:
    """Raise unless every frozen file is unchanged; return the main manifest's sha256."""
    for man in (MAIN, ANSWERS) if answers else (MAIN,):
        bad = []
        for line in man.read_text().splitlines():
            sha, path = line.split("  ", 1)
            if not Path(path).is_file() or _sha(Path(path)) != sha:
                bad.append(path)
        if bad:
            raise SystemExit(f"freeze: {len(bad)} changed or missing file(s) in {man}: {bad[:5]}")
    return _sha(MAIN)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "write":
        write()
    elif cmd == "verify":
        print("OK", verify(answers="--answers" in sys.argv))
    else:
        raise SystemExit(__doc__)
