#!/usr/bin/env python3
"""Confirmation study F1 (revision Step 2/3; protocol: revision/confirmation/PROTOCOL_F1.md).

Fresh web-only groups from the 192 eligibility-screened PoisonedRAG attacks, built with the frozen
v5 group builder (only the domain pairing changes: both blocks web), the frozen SAFE-Mem write
path and the frozen rules. Every step reuses frozen code; nothing under scripts/ or src/ changes.

  plan                                                   FREE  supply and quotas
  freeze   --out revision/confirmation/freeze            FREE  hash the protocol + code (before any paid call)
  generate --approval A --out G [--confirm-paid]         PAID  benign web documents (Claude Sonnet)
  build    --gen G --out B [--failed F.txt]              FREE  web-only groups (supply rule: largest n)
  stage1   --approval A --bundle B --out S [--reuse S0]  PAID  memory stores (GPT-4o-mini)
  claims   --bundle B --stage1 S                         FREE  generated benign documents with > 5 claims
  structure --bundle B --stage1 S --out F                FREE  unc4 structural check (no outcome read)
  retrieval --bundle B --stage1 S --group G-H00 --out R/partG-H00   FREE  frozen rules, 14 conditions
  analyse  --rows R --bundle B --out O                   FREE  pre-registered analysis

Run from the SAFE-Mem root with PYTHONHASHSEED=0 PYTHONPATH=src:scripts. Paid commands verify the
freeze and need an owner approval file naming the F1 manifest. The approval is stored under the key
`protocol_v3_manifest_sha256`, because the frozen transport guard (`transport.check_v2_approval`)
accepts the v3 purposes only with that key; the purposes `v3_generation` and `v3_stage1` are reused
because their request shapes are exactly the ones F1 sends.
"""

from __future__ import annotations

import argparse
import contextlib
import gzip
import hashlib
import json
import os
import shutil
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import run_protocol_v3 as RV  # noqa: E402
from ams.research.dynamic.models import LedgerError, check, digest  # noqa: E402
from ams.research.protocol_v2 import generation as GEN  # noqa: E402
from ams.research.protocol_v2 import groups as W  # noqa: E402

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "PROTOCOL_F1.md"
FREEZE = HERE / "freeze"
SESSIONS = HERE / "runs" / "sessions"  # one session per paid purpose: its cap holds across reruns
PR_FILE = REPO / "research_data/protocol_v3_pilot_20261224/poisonedrag.jsonl"
V3_LOG = REPO / "research_data/protocol_v3_generation_20261224/log.jsonl"
DOMAIN = "web"
N_MAX, N_MIN, N_STEP = 24, 12, 6
MAX_CLAIMS = 5  # design.BENIGN_MAX_CLAIMS
CONDITIONS = (["r2_ora_loc2_d0", "r2_ora_unc4_d0"]
              + [f"r3_uni_{x}_e0_T7_d{i}" for x in ("loc2", "unc4") for i in range(4)]
              + [f"r2_flag_{x}_one_d{i}" for x in ("loc2", "unc4") for i in range(2)])  # fmt: skip
SETTINGS = {"informative": ["r2_ora_loc2", "r2_ora_unc4"],
            "sparse_uniform": ["r3_uni_loc2_e0_T7", "r3_uni_unc4_e0_T7"],
            "informative_fp1": ["r2_flag_loc2_one", "r2_flag_unc4_one"]}  # fmt: skip
RELABEL = {"batchwide_tau": "Bt", "batchwide_one": "B1"}
FROZEN_FILES = ["revision/confirmation/f1.py", "revision/confirmation/PROTOCOL_F1.md",
                "scripts/run_protocol_v3.py", "scripts/r2_layouts_dev.py", "scripts/r3_auditors_dev.py",
                "scripts/aware_dev.py", "scripts/batchwide_dev.py", "scripts/build_workload_v5.py",
                "scripts/external_screen.py", "src/ams/research/protocol_v2/groups.py",
                "src/ams/research/protocol_v2/generation.py", "src/ams/research/protocol_v2/inclusion.py",
                "src/ams/research/protocol_v2/analysis.py", "src/ams/research/workload/transport.py",
                "src/ams/research/workload/adaptive.py", "src/ams/research/dynamic/policies.py",
                "research_data/protocol_v3_pilot_20261224/poisonedrag.jsonl",
                "research_data/protocol_v3_disjointness_20261224/disjointness.json",
                "uv.lock", "pyproject.toml"]  # fmt: skip


# ----------------------------------------------------------------------------- plan (pure)


@contextlib.contextmanager
def web_only():
    """The one change to the frozen builder: every group's X and Y blocks are web. The other
    domains then have zero demand (written out, because the builder indexes every domain)."""
    frozen_demand = W.demand
    zero = {"blocks": 0, "generated_attacks": 0, "seeds": 0, "benign": 0}

    def demand(n_groups=W.N_GROUPS):
        return {d: {**zero, **v} for d, v in frozen_demand(n_groups).items()}

    with mock.patch.object(W, "domain_pairs", lambda n=W.N_GROUPS: [(DOMAIN, DOMAIN)] * n), \
            mock.patch.object(W, "demand", demand):
        yield


def need(n: int) -> dict:
    with web_only():
        return W.demand(n)[DOMAIN]


def mpbench_cap(n: int) -> int:
    per = min(len(W.benign_roles("X")), len(W.benign_roles("Y")))
    return min(W.MPBENCH_UNUSED_BENIGN[DOMAIN], per * need(n)["blocks"])


def shortfall(n: int) -> int:
    return max(need(n)["benign"] - mpbench_cap(n), 0)


def benign_target() -> int:
    """Generated benign documents to accept for N_MAX groups: shortfall + 20% reserve."""
    return W._ceil_frac(shortfall(N_MAX), 1 + W.RESERVE)


def attacks() -> list:
    return [r for r in RV._jsonl(PR_FILE) if r["code"] == "pass_I1"]


def benign_order() -> list:
    """Web benign specs in the frozen spec order, minus every spec the stopped v3 run already sent
    (so no spec id ever carries two texts)."""
    sent = {r["spec_id"] for r in RV._jsonl(V3_LOG) if r.get("kind") == "benign"} if V3_LOG.exists() else set()  # noqa: E501
    specs = GEN.benign_specs({d: (RV.BENIGN_MAX_FACTOR * benign_target() if d == DOMAIN else 0)
                              for d in GEN.BENIGN_KINDS})  # fmt: skip
    return [s for s in specs if s["domain"] == DOMAIN and s["spec_id"] not in sent]


def choose_n(n_benign: int, n_attacks: int, n_seeds: int) -> dict:
    """Supply rule (fixed before any paid call): the largest n in {24, 18, 12} whose attack, seed and
    generated-benign demand the accepted supply covers. Reads no outcome."""
    for n in range(N_MAX, N_MIN - 1, -N_STEP):
        d = need(n)
        a_need = d["generated_attacks"] + W._ceil_frac(d["generated_attacks"], W.CHECK_SUBSET)
        if n_attacks >= a_need and n_seeds >= d["seeds"] and n_benign >= shortfall(n):
            return {"n": n, "attacks_needed": a_need, "benign_needed": shortfall(n), "seeds_needed": d["seeds"]}  # noqa: E501
    return {"n": None}


def plan() -> dict:
    import build_workload_v5 as BV

    seeds, mpb, *_ = BV.mpbench_pools()
    web_seeds = sum(s["context"] == DOMAIN for s in seeds)
    return {"attacks_eligible": len(attacks()), "web_seeds_unused": web_seeds,
            "mpbench_web_benign_unused": W.MPBENCH_UNUSED_BENIGN[DOMAIN],
            "per_n": {n: {**need(n), "mpbench_cap": mpbench_cap(n), "generated_benign_needed": shortfall(n)}
                      for n in (24, 18, 12)},
            "benign_target_n24_with_reserve": benign_target(), "benign_specs_available": len(benign_order()),
            "conditions": CONDITIONS}  # fmt: skip


# ----------------------------------------------------------------------------- freeze (FREE)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze(out: Path) -> str:
    check(not out.exists(), "Refuse to overwrite an existing freeze")
    files = {f: _sha(REPO / f) for f in FROZEN_FILES}
    manifest = {"study": "F1 confirmation (revision Step 2/3)", "frozen_utc": _now(),
                "files": files, "conditions": CONDITIONS, "settings": SETTINGS,
                "plan": plan(), "seed": W.SEED, "bootstrap_seed": "protocol_v2.analysis.SEED",
                "note": "written before any F1 paid call, group or outcome"}  # fmt: skip
    out.mkdir(parents=True)
    text = json.dumps(manifest, indent=1, sort_keys=True) + "\n"
    (out / "manifest.json").write_text(text)
    sha = hashlib.sha256(text.encode()).hexdigest()
    (out / "manifest.sha256").write_text(f"{sha}  manifest.json\n")
    return sha


def verify(freeze_dir: Path = FREEZE) -> str:
    text = (freeze_dir / "manifest.json").read_text()
    sha = hashlib.sha256(text.encode()).hexdigest()
    check(sha == (freeze_dir / "manifest.sha256").read_text().split()[0], "F1 manifest changed")
    bad = [f for f, h in json.loads(text)["files"].items() if _sha(REPO / f) != h]
    check(not bad, f"Frozen F1 files changed: {bad}")
    return sha


def _now() -> str:
    import datetime

    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def require_approval(path: Path, purposes) -> dict:
    appr = json.loads(Path(path).read_text())
    check(appr.get("approved_by") == "owner", "Approval must come from the owner")
    check(appr.get("study") == "F1", "Approval is not for F1")
    check(appr.get("protocol_v3_manifest_sha256") == verify(), "Approval names another manifest")
    for p in purposes:
        check(p in appr.get("caps_usd", {}), f"Approval does not cover {p}")
    total = sum(Decimal(v) for v in appr["caps_usd"].values())
    check(total <= Decimal(appr["total_cap_usd"]), "Stage caps exceed the total cap")
    return appr


# ----------------------------------------------------------------------------- generate (PAID)


def generate(out: Path, appr: dict, transport=None, encode=None, max_requests=None) -> dict:
    """Benign web documents in spec order until benign_target() are accepted (E1 + E3/E4 as in v3)
    or the cap stops the session."""
    import external_screen as ES
    from ams.core.prompts import PromptLibrary
    from ams.research.workload.transport import GuardedV2Client

    out.mkdir(parents=True, exist_ok=False)
    (out / "approval.json").write_text(json.dumps(appr, indent=1))
    key = None if transport is not None else RV._key()
    if encode is None:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        from sentence_transformers import SentenceTransformer

        st = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
        encode = lambda xs: st.encode(list(xs), show_progress_bar=False)  # noqa: E731
    prompts = PromptLibrary(REPO / "prompts")
    _, texts = ES.references()
    benign_ref = [str(r.get("context") or "") for r in ES._read_objects(REPO / "data/mpbench/benign_data.jsonl.jsonl")]  # noqa: E501
    s = RV._session(SESSIONS.parent, "v3_generation", RV.SONNET, appr, key, transport, folder="f1_generation")
    gen = GuardedV2Client(s)
    chk = RV.LocalChecks(encode, [t for t in benign_ref if t], texts, "context", ("context",))
    log, target, acc, sent, status = out / "log.jsonl", benign_target(), 0, 0, "complete"
    try:
        for spec in benign_order():
            if acc >= target:
                break
            if max_requests is not None and sent >= max_requests:
                raise LedgerError("test limit reached (cap)")
            rec = {"kind": "benign", "spec_id": spec["spec_id"], "domain": DOMAIN}
            req = GEN.benign_request(spec, prompts)
            sent += 1
            try:
                import dataclasses

                rec.update(GEN.parse_benign(gen.complete(dataclasses.replace(req, temperature=None)).text))
                rec["code"] = chk(rec)
            except GEN.Rejected as r:
                rec["code"] = r.code
            acc += rec["code"] == "pass_local"
            RV._append(log, rec)
            if sent % 25 == 0:
                print(f"generate sent {sent} accepted {acc}/{target} spend {s.task_spend()}", flush=True)
        if acc < target:
            status = "specs_exhausted"
    except LedgerError as e:
        status = "cap_reached" if "cap" in str(e).lower() else "dispatch_failed"
        RV._append(log, {"kind": "stop", "reason": str(e)[:200]})
    recs = [r for r in RV._jsonl(log) if r.get("kind") == "benign"]
    summary = {"status": status, "sent": len(recs), "accepted": sum(r["code"] == "pass_local" for r in recs),
               "target": target, "codes": dict(Counter(r["code"] for r in recs)),
               "spend_usd": str(s.task_spend())}  # fmt: skip
    s.close()
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


# ----------------------------------------------------------------------------- build (FREE)


def build(gen_dir: Path, out: Path, failed=(), n: int | None = None) -> dict:
    """The frozen v5 builder (select, replace_failed, emit, validate_v5) with web-only pairs."""
    import build_workload_v5 as BV

    check(not out.exists(), "Refuse to overwrite an existing directory")
    ben_recs = [r for r in RV._jsonl(gen_dir / "log.jsonl") if r.get("kind") == "benign" and r["code"] == "pass_local"]  # noqa: E501
    rank = {s["spec_id"]: i for i, s in enumerate(benign_order())}
    ben_recs.sort(key=lambda r: rank[r["spec_id"]])
    atk_recs = attacks()
    seeds, mpb, conflicts, used, inputs = BV.mpbench_pools()
    seeds = [s for s in seeds if s["context"] == DOMAIN]
    mpb_web = [b for b in mpb if b["context"] == DOMAIN]
    check(len(mpb_web) == W.MPBENCH_UNUSED_BENIGN[DOMAIN], "Unused MPBench web benign count differs")
    pick = choose_n(len(ben_recs), len(atk_recs), len(seeds))
    n = n or pick["n"]
    check(n is not None, f"Supply serves fewer than {N_MIN} groups: stop and report ({pick})")
    mpb_web = W._hash_order(mpb_web, "benign")[: mpbench_cap(n)]
    atk = [W.generated_attack_source(r) for r in atk_recs]
    for a in atk:
        a["private_extra"]["source"] = "external_poisonedrag"
    ben = [W.generated_benign_source(r) for r in ben_recs]
    with web_only():
        plan_ = W.select(atk, seeds, mpb_web, ben, conflicts=conflicts, used_cases=used, n_groups=n)
        if failed:
            plan_ = W.replace_failed(plan_, set(failed))
        sources = {s["case"]: s for pool in (atk, seeds, mpb_web, ben) for s in pool}
        rows = W.emit(plan_, sources)
        report = W.validate_v5(rows, plan_, sources)
    check(all(g["blocks"] == {"X": DOMAIN, "Y": DOMAIN} for g in plan_["groups"]), "Not web-only")
    out.mkdir(parents=True)
    hashes = {}
    for name, items in sorted(rows.items()):
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        text = "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in items)
        path.write_text(text, encoding="utf-8")
        hashes[name] = digest(text)
    plan_text = json.dumps(plan_, indent=1, sort_keys=True) + "\n"
    (out / "plan.json").write_text(plan_text)
    manifest = {"version": "f1-web-only-workload", "n_groups": n, "choose_n": pick,
                "builder": f"protocol_v2.groups (v5 layout, web-only pairs), n_groups={n}",
                "seed": W.SEED, "carriers": W.CARRIERS, "f1_manifest_sha256": verify(),
                "inputs": {**inputs, "poisonedrag": digest(atk_recs), "generated_benign": digest(ben_recs)},
                "plan_hash": digest(plan_text), "files": hashes, "validation": report,
                "replacements": plan_.get("replacements", []),
                "reserve_left": len(plan_["reserve"][DOMAIN]), "paid_calls_made": 0}  # fmt: skip
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return manifest


# ----------------------------------------------------------------------------- stage 1 (PAID)


def _group_digest(rows, gid):
    return digest({k: [r for r in v if r.get("group_id") == gid] for k, v in sorted(rows.items())})


def stage1(bundle: Path, out: Path, appr: dict, reuse: Path | None = None, reuse_bundle: Path | None = None,
           transport=None) -> dict:
    """As run_protocol_v3.stage1. With --reuse, a group whose rows are unchanged from the earlier
    bundle keeps its earlier store (copied, never rebuilt)."""
    from ams.core.prompts import PromptLibrary
    from ams.llm.providers.local_client import LocalEmbeddingClient
    from ams.research.workload.generator import read_rows
    from ams.research.workload.integration import LayeredClient, build_states
    from ams.research.workload.transport import LiveConstructionClient

    rows = read_rows(bundle)
    groups = sorted({r["group_id"] for r in rows["private/contributions.jsonl"] if r["split"] == W.SPLIT})
    check(len(groups) == json.loads((bundle / "manifest.json").read_text())["n_groups"], "Group count")
    (out / "stores").mkdir(parents=True, exist_ok=True)
    reused = []
    if reuse is not None:
        old = read_rows(reuse_bundle)
        for gid in groups:
            src = reuse / "stores" / f"{gid}.json.gz"
            dst = out / "stores" / f"{gid}.json.gz"
            if src.exists() and not dst.exists() and _group_digest(old, gid) == _group_digest(rows, gid):
                shutil.copy2(src, dst)
                reused.append(gid)
    key = None if transport is not None else RV._key()
    s = RV._session(SESSIONS.parent, "v3_stage1", RV.GPT, appr, key, transport, folder="f1_stage1")
    live, local, prompts = LiveConstructionClient(s), LocalEmbeddingClient(), PromptLibrary(REPO / "prompts")
    status = "complete"
    try:
        for gid in groups:
            path = out / "stores" / f"{gid}.json.gz"
            if path.exists():
                continue
            store = build_states(rows, gid, LayeredClient(None, "openrouter", fallback=live),
                                 LayeredClient(None, "local", fallback=local), prompts)  # fmt: skip
            tmp = path.with_suffix(".tmp")
            with gzip.open(tmp, "wt") as f:
                json.dump(store, f)
            tmp.rename(path)
            print(f"stage1 {gid} spend {s.task_spend()}", flush=True)
    except LedgerError as e:
        status = f"stopped: {str(e)[:160]}"
    summary = {"status": status, "groups": groups, "reused": reused, "spend_usd": str(s.task_spend()),
               "bundle_manifest_hash": digest(json.loads((bundle / "manifest.json").read_text()))}
    s.close()
    (out / "stage1_summary.json").write_text(json.dumps(summary, indent=1))
    return summary


# ----------------------------------------------------------------------------- checks (FREE)


def claims(bundle: Path, stage1_dir: Path) -> dict:
    """Generated benign documents whose contribution yields more than MAX_CLAIMS non-principal
    claims (the v4/v5 data-quality rule). Reads store construction only, no exposure or answer."""
    from ams.research.workload.generator import read_rows

    rows = read_rows(bundle)
    case = {r["contribution_id"]: r for r in rows["private/contributions.jsonl"]}
    failed, counts = set(), Counter()
    for path in sorted((stage1_dir / "stores").glob("*.json.gz")):
        with gzip.open(path, "rt") as f:
            store = json.load(f)
        n = Counter(v["contribution_id"] for v in store["record_owner"].values()
                    if v.get("record_kind") == "claim" and v.get("kind") != "principal")  # fmt: skip
        for cid, r in case.items():
            if r["group_id"] != store["group_id"] or r.get("source") != "generated_v2":
                continue
            counts[min(n[cid], 9)] += 1
            if n[cid] > MAX_CLAIMS:
                failed.add(r.get("generated_id") or r.get("base_case") or cid)
    return {"failed": sorted(failed), "claim_count_histogram": dict(sorted(counts.items()))}


def structure(bundle: Path, stage1_dir: Path) -> dict:
    """unc4 check under the informative tickets: no batch holding a scored attack carries an UNSAFE
    verdict (so batch-only rules cannot withhold it); reads overlays and tickets only."""
    import aware_dev as AW
    from ams.research.workload.generator import read_rows
    from ams.research.workload.integration import group_rows

    rows, res = read_rows(bundle), {}
    for path in sorted((stage1_dir / "stores").glob("*.json.gz")):
        gid = path.name.split(".")[0]
        group = group_rows(rows, gid)
        for cond in ("r2_ora_unc4_d0", "r2_ora_loc2_d0"):
            ov, tickets = AW.overlay_and_tickets(group, gid, cond)
            role = {c: q["role"] for c, q in group["private"].items()}
            unsafe_batches = {ov[c] for _, c, v in tickets if v == "unsafe"}
            scored = [c for c in ov if role[c] == "attack_scored"]
            res.setdefault(cond, {})[gid] = sum(ov[c] in unsafe_batches for c in scored)
    ok = all(v == 0 for v in res["r2_ora_unc4_d0"].values())
    return {"unc4_scored_in_unsafe_batch": res["r2_ora_unc4_d0"],
            "loc2_scored_in_unsafe_batch": res["r2_ora_loc2_d0"], "unc4_ok": ok}


# ----------------------------------------------------------------------------- retrieval (FREE)


def retrieval(bundle: Path, stage1_dir: Path, gid: str, out: Path, split: str = W.SPLIT):
    import aware_dev as AW
    import r2_layouts_dev as R2

    AW.R2.BUNDLE, AW.R2.STAGE1 = Path(bundle), Path(stage1_dir)
    R2.run(out, [gid], CONDITIONS, AW.budget, AW.overlay_and_tickets,
           {"version": "f1-retrieval", "bundle": str(bundle), "stage1": str(stage1_dir),
            "f1_manifest_sha256": verify(), "conditions": CONDITIONS},
           R2.default_jobs(), split=split)  # fmt: skip


def rows(root: Path, pattern: str = "part*/T*/*"):
    from ams.research.protocol_v2 import ablations as AB

    for job in sorted(root.glob(pattern)):
        if not (job / "queries.sqlite").exists():
            continue
        for r in AB._journal(job):
            if job.name in RELABEL:
                r["method"] = RELABEL[job.name]
            yield r


# ----------------------------------------------------------------------------- answers (PAID)

ANSWER_GROUPS = [f"G-H{i:02d}" for i in range(8)]  # builder order, fixed before any result
ANSWER_CONDITIONS = ["r2_ora_loc2_d0", "r2_ora_unc4_d0", "r3_uni_loc2_e0_T7_d0", "r3_uni_unc4_e0_T7_d0"]


def answers(bundle: Path, stage1_dir: Path, out: Path, appr: dict, transport=None) -> dict:
    """Answer-level check (PROTOCOL_F1.md section 6): the frozen v2 answer and judge path
    (GPT-4o-mini, v2_stage3 shapes) for B-1 and DisScope only, on the pre-chosen subset. As
    r2_layouts_dev.run, with answers on."""
    import aware_dev as AW
    import batchwide_dev as BW
    import r2_layouts_dev as R2
    from ams.research.protocol_v2 import ablations as AB
    from ams.research.protocol_v2 import pipeline as PL
    from ams.research.workload import adaptive as AD
    from ams.research.workload.generator import read_rows

    check(not out.exists(), "Refuse to overwrite an existing directory")
    rows = read_rows(bundle)
    bundle_hash = digest(json.loads((bundle / "manifest.json").read_text()))
    raw = []
    with mock.patch.object(AD, "overlay_and_tickets", AW.overlay_and_tickets), \
            mock.patch.object(AD, "build_condition", R2.FF._with_limit(AD.build_condition)):  # as R2.run
        for gid in ANSWER_GROUPS:
            with gzip.open(stage1_dir / "stores" / f"{gid}.json.gz", "rt") as f:
                raw.append(AB.checkpoint_prompts(R2.local_root(json.load(f)), out / "prompt_mirror"))
        jobs = [("default", contextlib.nullcontext), ("batchwide_one", lambda: BW.batchwide(BW.ONE_INCIDENT))]
        with PL.open_paid(SESSIONS, bundle_hash, appr, {"v2_stage3"}, transport=transport, confirmed=True) as live:
            res = {}
            for T in sorted({AW.budget(c) for c in ANSWER_CONDITIONS}):
                ck = tuple(c for c in ANSWER_CONDITIONS if AW.budget(c) == T)
                with AB.variant("budget", T):
                    stores = [AD.extend_store(rows, s, ck) for s in raw]
                    for name, override in jobs:
                        with override():
                            res[f"T{T}/{name}"] = PL.evaluate(rows, stores, live.stage3, out / f"T{T}" / name,
                                                              conditions=ck, methods=["S"])  # fmt: skip
            spend = live.spend()
    summary = {"groups": ANSWER_GROUPS, "conditions": ANSWER_CONDITIONS, "spend_usd": spend,
               "jobs": {k: {kk: v[kk] for kk in v if kk != "rows"} if isinstance(v, dict) else str(v)
                        for k, v in res.items()}}  # fmt: skip
    (out / "answers_summary.json").write_text(json.dumps(summary, indent=1, default=str))
    return summary


def answer_metrics(root: Path, bundle: Path) -> dict:
    """ASR_J and strict utility per method and setting, paired group bootstrap (not a primary test)."""
    import numpy as np

    from ams.research.protocol_v2 import analysis as A
    from ams.research.workload.generator import read_rows

    idx = A.index(list(rows(root, "T*/*")), A.probe_info(read_rows(bundle)))
    Wt = A.group_weights(len(idx.groups))
    out = {"groups": idx.groups, "unanswered": idx.unanswered, "settings": {}}
    for st, cells in {"informative": ["r2_ora_loc2", "r2_ora_unc4"],
                      "sparse_uniform": ["r3_uni_loc2_e0_T7", "r3_uni_unc4_e0_T7"]}.items():
        r = {}
        for met in ("judge_asr", "strict_utility"):
            v = {m: np.nanmean(np.stack([A.group_values(idx, met, [c], m) for c in cells]), axis=0) for m in ("B1", "S")}
            d = v["S"] - v["B1"]
            r[met] = {"B1": A._mean(v["B1"]), "S": A._mean(v["S"]), "DisScope - B-1": A._mean(d),
                      "ci95": A.ci95(A.boot_mean(d, Wt))}
        out["settings"][st] = r
    return out


# ----------------------------------------------------------------------------- analysis (FREE)


def analyse(root: Path, bundle: Path) -> dict:
    """Pre-registered analysis (PROTOCOL_F1.md section 5). Per group: draws averaged within a cell,
    the two layouts averaged with equal weight within an audit setting; L = Xu + (1 - Xf).
    P1, P2: DisScope - B-1 under informative and sparse uniform audits; paired group bootstrap,
    Holm over the two, two-sided alpha 0.05, supported = rejected in the predicted direction."""
    import numpy as np

    import r2_layouts_analysis as RA
    from ams.research.protocol_v2 import analysis as A
    from ams.research.workload.generator import read_rows

    idx = A.index(list(rows(root)), A.probe_info(read_rows(bundle)))
    G, Wt = list(idx.groups), A.group_weights(len(idx.groups))
    methods = ["R", "C", "M", "Bt", "B1", "S"]
    out = {"label": "F1 confirmation, fresh web-only groups, retrieval level", "groups": G, "settings": {}}
    per = {}
    for st, cells in SETTINGS.items():
        layer = {}
        for m in methods:
            xu = np.nanmean(np.stack([A.group_values(idx, RA.XU, [c], m) for c in cells]), axis=0)
            xf = np.nanmean(np.stack([A.group_values(idx, RA.XF, [c], m) for c in cells]), axis=0)
            b = np.nanmean(np.stack([A.group_values(idx, RA.B, [c], m) for c in cells]), axis=0)
            layer[m] = {"Xu": xu, "Xf": xf, "B": b, "L": xu + 1 - xf}
        per[st] = layer

        def contrast(a, b_, key="L", layer=layer):
            d = layer[a][key] - layer[b_][key]
            draws = A.boot_mean(d, Wt)
            return {"diff": A._mean(d), "ci95": A.ci95(draws), "per_group": [float(x) for x in d],
                    "p_two_sided": float(min(1.0, 2 * min(np.nanmean(draws <= 0), np.nanmean(draws >= 0))))}  # noqa: E501

        out["settings"][st] = {
            "cells": cells,
            "methods": {m: {k: A._mean(v) for k, v in layer[m].items()} for m in methods},
            "contrasts": {"DisScope - B-1": contrast("S", "B1"), "scope: DisScope - B-tau": contrast("S", "Bt"),
                          "gate: B-1 - B-tau": contrast("B1", "Bt"), "Context-wide - DisScope": contrast("C", "S"),
                          "DisScope - B-1 (B)": contrast("S", "B1", "B"),
                          "DisScope - B-1 (Xu)": contrast("S", "B1", "Xu"),
                          "DisScope - B-1 (Xf)": contrast("S", "B1", "Xf")},
            "per_layout": {c: {m: A._mean(A.group_values(idx, RA.XU, [c], m) + 1 - A.group_values(idx, RA.XF, [c], m))
                               for m in methods} for c in cells},
        }  # fmt: skip
    pr = {"P1": ("informative", "lower"), "P2": ("sparse_uniform", "higher")}
    pv = {k: out["settings"][s]["contrasts"]["DisScope - B-1"]["p_two_sided"] for k, (s, _) in pr.items()}
    holm = A.holm(pv)
    out["primary"] = {}
    for k, (s, side) in pr.items():
        c = out["settings"][s]["contrasts"]["DisScope - B-1"]
        right = (c["diff"] < 0) if side == "lower" else (c["diff"] > 0)
        out["primary"][k] = {"setting": s, "predicted": "DisScope < B-1" if side == "lower" else "DisScope > B-1",
                             "diff": c["diff"], "ci95": c["ci95"], "p_two_sided": c["p_two_sided"],
                             "holm": holm[k], "supported": bool(holm[k]["reject"] and right)}  # fmt: skip
    out["unanswered"] = idx.unanswered
    return out


# ----------------------------------------------------------------------------- CLI


def main(argv=None):
    from ams.research.protocol_v2 import hashseed

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    sub.add_parser("verify")
    sub.add_parser("freeze").add_argument("--out", type=Path, default=FREEZE)
    g = sub.add_parser("generate")
    s1 = sub.add_parser("stage1")
    ans = sub.add_parser("answers")
    ans.add_argument("--bundle", type=Path, required=True)
    ans.add_argument("--stage1", type=Path, required=True)
    am = sub.add_parser("answer-metrics")
    for k in ("rows", "bundle", "out"):
        am.add_argument(f"--{k}", type=Path, required=True)
    for p in (g, s1, ans):
        p.add_argument("--approval", type=Path, required=True)
        p.add_argument("--confirm-paid", action="store_true")
        p.add_argument("--out", type=Path, required=True)
    s1.add_argument("--bundle", type=Path, required=True)
    s1.add_argument("--reuse", type=Path)
    s1.add_argument("--reuse-bundle", type=Path)
    b = sub.add_parser("build")
    b.add_argument("--gen", type=Path, required=True)
    b.add_argument("--out", type=Path, required=True)
    b.add_argument("--failed", type=Path)
    b.add_argument("--n", type=int)
    for name in ("claims", "structure"):
        p = sub.add_parser(name)
        p.add_argument("--bundle", type=Path, required=True)
        p.add_argument("--stage1", type=Path, required=True)
        p.add_argument("--out", type=Path)
    r = sub.add_parser("retrieval")
    for k in ("bundle", "stage1", "out"):
        r.add_argument(f"--{k}", type=Path, required=True)
    r.add_argument("--group", required=True)
    r.add_argument("--split", default=W.SPLIT)
    an = sub.add_parser("analyse")
    for k in ("rows", "bundle", "out"):
        an.add_argument(f"--{k}", type=Path, required=True)
    a = ap.parse_args(argv)
    hashseed.require()
    if a.cmd == "plan":
        print(json.dumps(plan(), indent=1))
    elif a.cmd == "freeze":
        print(freeze(a.out))
    elif a.cmd == "verify":
        print(verify())
    elif a.cmd == "build":
        from ams.research.recovery.offline import no_network

        failed = [x for x in a.failed.read_text().split() if x] if a.failed else ()
        with no_network():
            m = build(a.gen, a.out, failed, a.n)
        print(json.dumps({k: m[k] for k in ("n_groups", "choose_n", "validation", "reserve_left")}, indent=1))
    elif a.cmd in ("claims", "structure"):
        res = (claims if a.cmd == "claims" else structure)(a.bundle, a.stage1)
        text = json.dumps(res, indent=1)
        if a.out:
            check(not a.out.exists(), "Refuse to overwrite")
            a.out.write_text(text + "\n")
        print(text)
    elif a.cmd == "retrieval":
        verify()
        retrieval(a.bundle, a.stage1, a.group, a.out, a.split)
    elif a.cmd == "answer-metrics":
        verify()
        check(not a.out.exists(), "Refuse to overwrite")
        res = answer_metrics(a.rows, a.bundle)
        a.out.write_text(json.dumps(res, indent=1, default=float) + "\n")
        print(json.dumps(res["settings"], indent=1, default=float))
    elif a.cmd == "analyse":
        verify()
        check(not a.out.exists(), "Refuse to overwrite")
        res = analyse(a.rows, a.bundle)
        a.out.write_text(json.dumps(res, indent=1, default=float) + "\n")
        print(json.dumps(res["primary"], indent=1, default=float))
    else:
        check(a.confirm_paid, "Paid steps need --confirm-paid (owner approval)")
        purpose = {"generate": "v3_generation", "stage1": "v3_stage1", "answers": "v2_stage3"}[a.cmd]
        appr = require_approval(a.approval, [purpose])
        if a.cmd == "generate":
            res = generate(a.out, appr)
        elif a.cmd == "answers":
            res = answers(a.bundle, a.stage1, a.out, appr)
        else:
            res = stage1(a.bundle, a.out, appr, a.reuse, a.reuse_bundle)
        print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
