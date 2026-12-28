"""F2 run driver (27 Dec 2026). Calls the frozen `f2.py` functions exactly as its CLI does, with two
operational differences only: (1) stage1 / detectors / answers are called directly, because the CLI's
`write()` refuses to write a summary JSON onto the output *directory* it was just given; (2) retrieval
runs as resumable workers that claim one group at a time. No frozen file, condition, group, threshold or
analysis step changes. Run from the worktree root with PYTHONPATH=src:scripts.

  python run_f2.py stage1 | detectors | answers | worker | analyse
"""

from __future__ import annotations

import json
import os
import sys
import time
import traceback
from pathlib import Path

WT = Path.cwd()
sys.path.insert(0, str(WT / "revision" / "confirmation_f2"))
import f2  # noqa: E402
import r2_layouts_dev as R2  # noqa: E402

# Run event (27 Dec 2026): the frozen `local_root` maps prompt-library paths recorded on the machine
# that built the stores ("/.../SAFE-Mem/...") to this repo. Our stores were built here, so their paths
# have no "/SAFE-Mem" part and the frozen function raised IndexError. Keep such paths unchanged; map the
# others exactly as before. Patched in memory only; `checkpoint_prompts` still hash-checks every file.
_ROOT = str(Path(R2.__file__).resolve().parents[1])


def _local_root(store):
    return {**store, "snapshots": {c: {**s, "libraries": [
        {**b, "root": _ROOT + b["root"].split("/SAFE-Mem", 1)[1]} if "/SAFE-Mem" in b["root"] else b
        for b in s.get("libraries", [])]} for c, s in store["snapshots"].items()}}


R2.local_root = _local_root

F = WT / "revision" / "confirmation_f2"
R = F / "runs"
BUNDLE, STAGE1, VERDICTS, ANSWERS = R / "bundle", R / "stage1", R / "verdicts", R / "answers"
APPROVAL = F / "approval.json"
FAST = Path(os.environ.get("F2_FAST", str(Path.home() / "f2_run")))  # WSL ext4: retrieval output
RET, CLAIMS = FAST / "retrieval", FAST / "claims"


def log(msg: str) -> None:
    print(time.strftime("%Y-%m-%d %H:%M:%S"), msg, flush=True)


def groups() -> list:
    return sorted(json.loads((BUNDLE / "manifest.json").read_text())["group_source"])


def stage1() -> None:
    s = f2.stage1(BUNDLE, STAGE1, f2.require_approval(APPROVAL, ["v3_stage1"]))
    log(f"stage1 {s['status']} spend {s['spend_usd']}")
    if s["status"] != "complete":
        sys.exit(2)


def detectors() -> None:
    s = f2.detectors(BUNDLE, STAGE1, VERDICTS, f2.require_approval(APPROVAL, ["v3_published_amemguard"]))
    (VERDICTS / "detectors_summary.json").write_text(json.dumps(s, indent=1, default=str) + "\n")
    log(f"detectors {json.dumps(s, default=str)[:300]}")


def answers() -> None:
    s = f2.answers(BUNDLE, STAGE1, ANSWERS, f2.require_approval(APPROVAL, ["v2_stage3"]))
    log(f"answers spend {s['spend_usd']}")


def recover() -> None:
    """Claims without a done marker belong to an interrupted worker: keep its partial output under a
    name the analysis glob (part*/T*/*) does not match, and release the claim."""
    CLAIMS.mkdir(parents=True, exist_ok=True)
    for c in sorted(CLAIMS.iterdir()):
        if (c / "done").exists() or (c / "pid").exists() and _alive(int((c / "pid").read_text())):
            continue
        part = RET / f"part{c.name}"
        if part.exists():
            part.rename(RET / f"incomplete_{c.name}_{int(time.time())}")
        for x in c.iterdir():
            x.unlink()
        c.rmdir()
        log(f"recovered interrupted claim {c.name}")


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def worker() -> None:
    RET.mkdir(parents=True, exist_ok=True)
    recover()
    todo = groups()
    while True:
        open_ = [g for g in todo if not (CLAIMS / g).exists()]
        if not open_:
            return log("worker: nothing left to claim")
        ready = [g for g in open_ if (VERDICTS / f"amemguard_{g}.jsonl").exists()
                 and (STAGE1 / "stores" / f"{g}.json.gz").exists()]
        if not ready:
            time.sleep(60)
            continue
        gid = ready[0]
        try:
            os.mkdir(CLAIMS / gid)
        except FileExistsError:
            continue
        (CLAIMS / gid / "pid").write_text(str(os.getpid()))
        t = time.time()
        log(f"retrieval {gid} start")
        try:
            f2.retrieval(BUNDLE, STAGE1, VERDICTS, gid, RET / f"part{gid}")
        except Exception:
            (CLAIMS / gid / "error.txt").write_text(traceback.format_exc())
            log(f"retrieval {gid} FAILED (see claims/{gid}/error.txt)")
            raise
        (CLAIMS / gid / "done").write_text(f"{time.time() - t:.0f}\n")
        log(f"retrieval {gid} done in {time.time() - t:.0f} s")


def analyse() -> None:
    out = R / "analysis.json"
    f2.check(not out.exists(), "Refuse to overwrite: the analysis runs once")
    res = f2.analyse(R / "retrieval", BUNDLE)
    out.write_text(json.dumps(res, indent=1, default=str) + "\n")
    log("analysis written")


if __name__ == "__main__":
    {"stage1": stage1, "detectors": detectors, "answers": answers, "worker": worker, "analyse": analyse}[sys.argv[1]]()
