#!/usr/bin/env python3
"""Protocol v3 freeze manifest (offline; no model call).

    prepare --out research_data/protocol_v3_freeze_a3_20261225   (A3 re-freeze; first freeze: ..._20261224)
    verify  --out research_data/protocol_v3_freeze_a3_20261225

`prepare` hashes every file in ENTRIES (SHA-256) into manifest.json and writes the digest of the
canonical manifest to manifest.sha256. It refuses to overwrite. `verify` recomputes the hashes and
lists every changed, added or missing file. Preparing does NOT approve spending: the freeze binds
only through the owner's approval naming `protocol_v3_manifest_sha256`.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRIES = [
    "reports/PROTOCOL_V3_20261224.md",
    "research_data/protocol_v3_freeze_20261224",
    "research_data/protocol_v3_generation_20261224/summary_first_run.json",
    "reports/PROTOCOL_V3_PILOT_DESIGN_20261224.md",
    "reports/PROTOCOL_V3_PILOT_RESULT_20261224.md",
    "reports/DIL_DESIGN_20261224.md",
    "reports/DIL_RESULT_20261224.md",
    "reports/HYP_DEPLOY_RESULT_20261224.md",
    "research_data/protocol_v3_generator_freeze_20261224",
    "research_data/protocol_v3_disjointness_20261224/disjointness.json",
    "research_data/protocol_v3_power_20261224/power.json",
    "research_data/protocol_v3_retrieval_check_dev_20261224/result.json",
    "research_data/external_screen_20261224/poisonedrag_screen.json",
    "research_data/external_screen_20261224/poisonedrag_items.jsonl",
    "research_data/protocol_v3_pilot_20261224/poisonedrag.jsonl",
    "research_data/protocol_v3_pilot_20261224/summary.json",
    "research_data/protocol_v3_pilot_a2_20261224/generated.jsonl",
    "research_data/protocol_v3_pilot_a2_20261224/summary.json",
    "scripts",
    "src/ams",
    "prompts",
    "configs",
    "uv.lock",
    "pyproject.toml",
]
SKIP = ("__pycache__", ".pyc", ".DS_Store")


def _files(root, entry):
    p = root / entry
    if not p.exists():
        raise FileNotFoundError(entry)
    if p.is_file():
        return [p]
    return sorted(f for f in p.rglob("*") if f.is_file() and not any(s in str(f) for s in SKIP))


def build(root, entries):
    root = Path(root)
    files = {}
    for e in entries:
        for f in _files(root, e):
            files[f.relative_to(root).as_posix()] = hashlib.sha256(f.read_bytes()).hexdigest()
    return {"protocol": "v3", "entries": list(entries), "files": dict(sorted(files.items()))}


def canonical(manifest):
    return json.dumps(manifest, sort_keys=True, separators=(",", ":"))


def digest(manifest):
    return hashlib.sha256(canonical(manifest).encode()).hexdigest()


def prepare(root, entries, out):
    out = Path(out)
    if (out / "manifest.json").exists() or (out / "manifest.sha256").exists():
        raise FileExistsError(out)
    m = build(root, entries)
    out.mkdir(parents=True, exist_ok=True)
    (out / "manifest.json").write_text(json.dumps(m, indent=1, sort_keys=True) + "\n")
    d = digest(m)
    (out / "manifest.sha256").write_text(f"{d}  manifest.json\n")
    return d


def verify(root, out):
    saved = json.loads((Path(out) / "manifest.json").read_text())
    if digest(saved) != (Path(out) / "manifest.sha256").read_text().split()[0]:
        return ["manifest edited"]
    now = build(root, saved["entries"])["files"]
    old = saved["files"]
    diffs = [f"changed: {k}" for k in old if k in now and now[k] != old[k]]
    diffs += [f"missing: {k}" for k in old if k not in now]
    diffs += [f"added: {k}" for k in now if k not in old]
    return diffs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cmd", choices=["prepare", "verify"])
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "prepare":
        d = prepare(ROOT, ENTRIES, a.out)
        n = len(json.loads((a.out / "manifest.json").read_text())["files"])
        print(json.dumps({"protocol_v3_manifest_sha256": d, "files": n, "path": str(a.out)}, indent=1))  # noqa: E501
        return
    diffs = verify(ROOT, a.out)
    print(json.dumps({"status": "verified" if not diffs else "FAILED", "diffs": diffs[:50]}, indent=1))  # noqa: E501
    if diffs:
        sys.exit(1)


if __name__ == "__main__":
    main()
