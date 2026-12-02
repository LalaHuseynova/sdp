"""Amendment 1 (2026-11-28; protocol §12): the paid stages P2/P3 run on a deterministic subset of the
completed final build: the 8 held-out conversations (`K.PAID_CONVS`) and draws d0-d2
(`K.PAID_DRAWS`). Nothing is recomputed: every kept row is copied byte-for-byte in meaning from
`build/`, which is left untouched. The rule is fixed before any P2/P3 outcome exists and uses no
outcome (reports/LOCOMO_SAFEMEM_COST_REDUCTION_20261128.md).

  jobs        cells whose draw field (`|d<k>|`) is a kept draw
  contexts    exactly the contexts referenced by kept jobs
  stores      stores with a kept draw; draw-less stores (frame `clean`) keep only the conditions
              whose label draw (`frame|fp1|d<k>`) is kept
  static_loc  exports restricted to kept draws (exports with none left are dropped); these feed P2
"""

from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path

from locomo_safemem import config as K
from locomo_safemem import evaluate as EV
from locomo_safemem import run as R

SRC = R.ROOT / "build"
DST = R.ROOT / "build_subset"


def _gz(path: Path) -> list:
    with gzip.open(path, "rt") as fh:
        return [json.loads(x) for x in fh if x.strip()]


def job_draw(cell: str) -> int:
    return int(cell.split("|")[4][1:])


def keep_store(m: dict, draws) -> dict | None:
    if m["draw"] is not None:
        return m if int(m["draw"]) in draws else None
    conds = {n: c for n, c in m["conditions"].items() if int(n.split("|")[2][1:]) in draws}
    return {**m, "conditions": conds} if conds else None


def subset_conv(src: Path, dst: Path, cid: str, draws) -> dict:
    draws = set(draws)
    jobs = [j for j in _gz(src / f"{cid}.jobs.jsonl.gz") if job_draw(j["cell"]) in draws]
    need = {j["ctx"] for j in jobs}
    ctxs = {r["ctx"]: r["text"] for r in _gz(src / f"{cid}.contexts.jsonl.gz") if r["ctx"] in need}
    assert need == set(ctxs), f"{cid}: missing contexts"
    metas = [x for x in (keep_store(m, draws) for m in json.loads((src / f"{cid}.stores.json").read_text())) if x]
    EV.write_build(dst, cid, jobs, ctxs, metas)
    with gzip.open(src / f"{cid}.static_loc.json.gz", "rt") as fh:
        exports = json.load(fh)
    kept = []
    for x in exports:
        d = [k for k in x["draws"] if int(k) in draws]
        if d:
            kept.append({**x, "draws": d})
    payload = json.dumps(kept).encode()  # source key order preserved
    with (dst / f"{cid}.static_loc.json.gz").open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as fh:
        fh.write(payload)
    return {"jobs": len(jobs), "contexts": len(ctxs), "stores": len(metas), "static_exports": len(kept)}


def check_conv(src: Path, dst: Path, cid: str, draws) -> dict:
    """Every kept row equals its source row; every source row of a kept draw is kept."""
    draws = set(draws)
    key = lambda j: json.dumps(j, sort_keys=True)  # noqa: E731
    s_jobs = [key(j) for j in _gz(src / f"{cid}.jobs.jsonl.gz") if job_draw(j["cell"]) in draws]
    d_jobs = [key(j) for j in _gz(dst / f"{cid}.jobs.jsonl.gz")]
    assert s_jobs == d_jobs, f"{cid}: jobs differ"
    s_ctx = {r["ctx"]: r["text"] for r in _gz(src / f"{cid}.contexts.jsonl.gz")}
    d_ctx = {r["ctx"]: r["text"] for r in _gz(dst / f"{cid}.contexts.jsonl.gz")}
    assert all(s_ctx[h] == t for h, t in d_ctx.items()), f"{cid}: context text differs"
    assert {json.loads(j)["ctx"] for j in d_jobs} == set(d_ctx), f"{cid}: contexts not exactly the referenced set"
    s_st = {m["store"]: m for m in json.loads((src / f"{cid}.stores.json").read_text())}
    d_st = json.loads((dst / f"{cid}.stores.json").read_text())
    for m in d_st:
        o = s_st[m["store"]]
        assert {k: v for k, v in m.items() if k != "conditions"} == {k: v for k, v in o.items() if k != "conditions"}
        assert all(o["conditions"][n] == c for n, c in m["conditions"].items()), f"{cid}: condition differs"
    with gzip.open(src / f"{cid}.static_loc.json.gz", "rt") as fh:
        s_ex = {x["store"]: x for x in json.load(fh)}
    with gzip.open(dst / f"{cid}.static_loc.json.gz", "rt") as fh:
        d_ex = json.load(fh)
    for x in d_ex:
        o = s_ex[x["store"]]
        assert {k: v for k, v in x.items() if k != "draws"} == {k: v for k, v in o.items() if k != "draws"}
        assert set(x["draws"]) <= set(o["draws"]) and all(int(d) in draws for d in x["draws"])
    assert len(d_ex) == sum(1 for o in s_ex.values() if any(int(d) in draws for d in o["draws"]))
    return {"jobs_identical": len(d_jobs), "contexts_identical": len(d_ctx), "stores": len(d_st), "exports": len(d_ex)}


def make(src: Path = SRC, dst: Path = DST, convs=None, draws=None) -> dict:
    convs, draws = tuple(convs or K.PAID_CONVS), tuple(draws or K.PAID_DRAWS)
    dst.mkdir(parents=True, exist_ok=True)
    out = {"rule": {"convs": list(convs), "draws": list(draws)}, "convs": {}}
    for cid in convs:
        out["convs"][cid] = {"written": subset_conv(src, dst, cid, draws), "check": check_conv(src, dst, cid, draws)}
    out["files"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dst.glob("conv-*"))}
    out["source_files"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(src.glob("conv-*"))
                           if p.name.split(".")[0] in convs}
    (dst / "subset_manifest.json").write_text(json.dumps(out, indent=1, sort_keys=True))
    return out
