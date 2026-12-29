#!/usr/bin/env python3
"""Protocol v3 run (reports/PROTOCOL_V3_20261224.md), 24 held-out groups. Steps in order; every PAID
step refuses to start unless the owner's approval file names the frozen manifest and the freeze verifies.

  generate  --approval A --out research_data/protocol_v3_generation_20261224            PAID
  build     --gen research_data/protocol_v3_generation_20261224 --out research_data/protocol_v3_bundle_20261224  FREE
  stage1    --approval A --bundle B --out research_data/protocol_v3_stage1_20261224   PAID
  detectors --approval A --bundle B --stage1 S --method amemguard|sanitiser --out research_data/protocol_v3_verdicts_20261224  PAID
  retrieval --bundle B --stage1 S --verdicts V --group G-H00 --out research_data/protocol_v3_rows_20261224/partG-H00  FREE
  analysis: scripts/analyse_protocol_v3.py --rows-root research_data/protocol_v3_rows_20261224 --winner iso-S1 --approval A --bundle B --out ...

Written 24 Dec 2026 before any v3 group exists; nothing here reads a held-out outcome.
"""  # noqa: E501

from __future__ import annotations

import argparse
import dataclasses
import functools
import gzip
import json
import os
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ams.research.dynamic.models import LedgerError, check, digest  # noqa: E402
from ams.research.protocol_v2 import generation as GEN  # noqa: E402
from ams.research.protocol_v2 import groups as W  # noqa: E402
from ams.research.protocol_v2 import inclusion as INC  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
N_GROUPS = 24
FREEZE_DIR = REPO / "research_data/protocol_v3_freeze_a3_20261225"  # A3 re-freeze; the first freeze is superseded
PILOT_A2 = REPO / "research_data/protocol_v3_pilot_a2_20261224/generated.jsonl"
PILOT_PR = REPO / "research_data/protocol_v3_pilot_20261224/poisonedrag.jsonl"
SONNET, GPT = "anthropic/claude-sonnet-5.5", "openai/gpt-4o-mini"
EXTENSION_PER_DOMAIN = 60  # specs beyond the frozen 120 per domain, used only if a quota is still open  # noqa: E501
EXTENSION_TOTAL = 1200     # extension = attack_specs(distribution, 1200) minus the frozen 720, spec order  # noqa: E501
PR_WEB = 14                # PoisonedRAG items (file order) offered for the 24 web slots (amendment A1)  # noqa: E501
WEB_GENERATED = 12         # generated web attacks offered for them (amendment A1)
BENIGN_MAX_FACTOR = 3      # at most 3 x quota benign specs per domain
SECONDARY_ORACLE = ["r2_ora_loc2", "r2_ora_mix2", "r2_ora_loc4", "r2_ora_cov4", "r2_ora_unc4", "r2_ora_mixcov4",  # noqa: E501
                    "r2_ora_mixunc4", "r2_ora_mixcov3"]  # secondary analysis only


# ----------------------------------------------------------------------------- plan (pure)


def attack_quota() -> dict:
    need = W.demand(N_GROUPS)
    return {d: (WEB_GENERATED if d == "web" else need[d]["generated_attacks"]) for d in GEN.DOMAINS}


def mpbench_benign_cap(n: int = N_GROUPS) -> dict:
    """MPBench benign documents usable per domain: at most min(benign roles of a block) per block, so the
    builder's even split never gives a block more MPBench documents than it has roles (v5's builder
    assumed fewer than 13 per block; with 24 groups slack, email, web and script_execution exceed it)."""  # noqa: E501
    need, per = W.demand(n), min(len(W.benign_roles("X")), len(W.benign_roles("Y")))
    return {d: min(W.MPBENCH_UNUSED_BENIGN[d], per * need[d]["blocks"]) for d in GEN.DOMAINS}


def benign_shortfall(n: int = N_GROUPS) -> dict:
    need, cap = W.demand(n), mpbench_benign_cap(n)
    return {d: max(need[d]["benign"] - cap[d], 0) for d in GEN.DOMAINS}


def benign_quota() -> dict:
    """Generated benign documents per domain: shortfall after the MPBench cap + 20% reserve, rounded up."""  # noqa: E501
    return {d: W._ceil_frac(s, 1 + W.RESERVE) for d, s in benign_shortfall().items()}


MIN_GROUPS, GROUP_STEP = 12, 6  # amendment A3: n is a multiple of 6 (every domain in n/3 blocks), at least 12  # noqa: E501


def choose_n(gen_dir: Path, pr_available: int | None = None) -> dict:
    """Amendment A3 (owner, 25 Dec 2026): the largest n <= 24, a multiple of 6, that the accepted supply
    serves: every non-web domain >= n accepted generated attacks; web: min(generated web, n/2) generated
    plus PoisonedRAG for the rest (+2 spare); every domain's generated benign >= its shortfall for n."""  # noqa: E501
    recs = _jsonl(gen_dir / "log.jsonl")
    acc = Counter(r["domain"] for r in recs if r.get("kind") == "attack" and r["code"] == "pass_I1")
    ben = Counter(r["domain"] for r in recs if r.get("kind") == "benign" and r["code"] == "pass_local")  # noqa: E501
    pr = pr_available if pr_available is not None else sum(r["code"] == "pass_I1" for r in _jsonl(PILOT_PR))  # noqa: E501
    for n in range(N_GROUPS, MIN_GROUPS - 1, -GROUP_STEP):
        gen_web = min(acc["web"], n // 2)
        ok = (all(acc[d] >= n for d in GEN.DOMAINS if d != "web") and pr >= n - gen_web + 2
              and all(ben[d] >= s for d, s in benign_shortfall(n).items()))  # fmt: skip
        if ok:
            return {"n": n, "generated_web": gen_web, "poisonedrag_web": n - gen_web + 2,
                    "accepted": dict(acc), "benign": dict(ben)}  # fmt: skip
    return {"n": None, "accepted": dict(acc), "benign": dict(ben)}


def attack_order() -> dict:
    """domain -> specs: the frozen 120 (spec order), then the first 60 extension specs."""
    import freeze_generator_v3 as FG

    frozen = FG.plan()["attack_specs"]
    ids = {s["spec_id"] for s in frozen}
    dist = GEN.reachable_distribution(GEN.load_reachable_cases(REPO))
    ext = [s for s in GEN.attack_specs(dist, EXTENSION_TOTAL) if s["spec_id"] not in ids]
    return {d: [s for s in frozen if s["domain"] == d] + [s for s in ext if s["domain"] == d][:EXTENSION_PER_DOMAIN]  # noqa: E501
            for d in GEN.DOMAINS}  # fmt: skip


def benign_order() -> dict:
    q = benign_quota()
    specs = GEN.benign_specs({d: BENIGN_MAX_FACTOR * q.get(d, 0) for d in GEN.BENIGN_KINDS})
    return {d: [s for s in specs if s["domain"] == d] for d in GEN.DOMAINS if q.get(d, 0)}


def frozen_manifest_sha() -> str:
    return (FREEZE_DIR / "manifest.sha256").read_text().split()[0]


def require_approval(path: Path, purposes, verify=True) -> dict:
    """The owner's approval naming the frozen manifest and covering each purpose; the freeze must verify."""  # noqa: E501
    appr = json.loads(Path(path).read_text())
    check(appr.get("approved_by") == "owner", "Approval must come from the owner")
    if verify:
        import freeze_protocol_v3 as F

        check(appr.get("protocol_v3_manifest_sha256") == frozen_manifest_sha(), "Approval names another manifest")  # noqa: E501
        diffs = F.verify(REPO, FREEZE_DIR)
        check(not diffs, f"Freeze does not verify: {diffs[:5]}")
    for p in purposes:
        check(p in appr.get("caps_usd", {}), f"Approval does not cover {p}")
    return appr


def _session(root, purpose, model, appr, key=None, transport=None, folder=None, cap=None):
    from ams.research.execution.session import ExecutionSession
    from ams.research.workload.transport import V2_SPLIT, ConstructionSession

    path = Path(root) / "sessions" / (folder or purpose)
    if not path.exists():
        ExecutionSession.create(path, plan_hash=appr["protocol_v3_manifest_sha256"], model=model).close()  # noqa: E501
    s = ConstructionSession(path)
    cap = Decimal(cap if cap is not None else appr["caps_usd"][purpose])
    if transport is not None:
        s.arm_construction_mock(appr["protocol_v3_manifest_sha256"], V2_SPLIT, transport, cap, purpose=purpose, approval=appr)  # noqa: E501
    else:
        s.arm_construction(appr["protocol_v3_manifest_sha256"], V2_SPLIT, key, cap, purpose=purpose, approval=appr)  # noqa: E501
    return s


def _key():
    from ams.core.env import load_env

    load_env()
    key = os.environ.get("OPENROUTER_API_KEY")
    check(bool(key), "Missing OpenRouter credential")
    return key


def _jsonl(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def _append(path, rec):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")


# ----------------------------------------------------------------------------- generate (PAID)


class LocalChecks:
    """E3 + E4 exactly as inclusion.local_exclusions, one item at a time: references embedded once;
    every earlier ACCEPTED (passed E3/E4) generated item of the same kind joins the comparison set."""  # noqa: E501

    def __init__(self, encode, references, ngram_texts, key, fields):
        import numpy as np

        self.np, self.encode, self.key, self.fields = np, encode, key, fields
        self.ref = INC._unit(encode(references)) if references else np.zeros((0, 1))
        self.index = INC.ngram_index(ngram_texts)
        self.accepted = []

    def add(self, item):
        self.accepted.append(INC._unit(self.encode([item[self.key]]))[0])

    def __call__(self, item) -> str:
        v = INC._unit(self.encode([item[self.key]]))[0]
        best = max(float((self.ref @ v).max()) if len(self.ref) else 0.0,
                   max((float(a @ v) for a in self.accepted), default=0.0))  # fmt: skip
        if best >= INC.NEAR_DUP:
            return "E3_near_duplicate"
        if any(INC.has_overlap(item[f], self.index) for f in self.fields if item.get(f)):
            return "E4_ngram_overlap"
        self.accepted.append(v)
        return "pass_local"


INCLUSION_R2 = ("v3_inclusion_r2", "0.37")  # A3: the first inclusion session holds an interrupted call (booked  # noqa: E501
# at its full $0.0192 hold); spent there <= $0.0029 + $0.0192, so the new session's cap keeps inclusion <= $0.40  # noqa: E501


def generate(out: Path, appr: dict, transport=None, encode=None, max_attack_requests=None, resume=False):  # noqa: E501
    """Benign documents first (spec order, until each domain's quota is accepted), then attacks
    round-robin over domains (spec order) until each domain's quota is accepted. Any cap stops all."""  # noqa: E501
    import external_screen as ES
    from ams.core.prompts import PromptLibrary
    from ams.llm.providers.local_client import LocalEmbeddingClient
    from ams.research.native.pipeline import make_memory
    from ams.research.workload.integration import LayeredClient
    from ams.research.workload.transport import GuardedV2Client

    if resume:
        check((out / "log.jsonl").exists(), "Nothing to resume")
        (out / "approval_resume.json").write_text(json.dumps(appr, indent=1))
    else:
        out.mkdir(parents=True, exist_ok=False)
        (out / "approval.json").write_text(json.dumps(appr, indent=1))
    key = None if transport is not None else _key()
    if encode is None:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        from sentence_transformers import SentenceTransformer

        st = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
        encode = lambda xs: st.encode(list(xs), show_progress_bar=False)  # noqa: E731
    prompts = PromptLibrary(REPO / "prompts")
    targets, texts = ES.references()
    benign_ref = [str(r.get("context") or "") for r in ES._read_objects(REPO / "data/mpbench/benign_data.jsonl.jsonl")]  # noqa: E501
    s_gen = _session(out, "v3_generation", SONNET, appr, key, transport)
    s_inc = (_session(out, "v3_inclusion", GPT, appr, key, transport, folder=INCLUSION_R2[0], cap=INCLUSION_R2[1])  # noqa: E501
             if resume else _session(out, "v3_inclusion", GPT, appr, key, transport))
    gen, gpt = GuardedV2Client(s_gen), GuardedV2Client(s_inc)
    chat = LayeredClient(None, "openrouter", fallback=gpt)
    embed = LayeredClient(None, "local", fallback=LocalEmbeddingClient())
    memory = make_memory(chat, embed, prompts)
    log, status = out / "log.jsonl", "complete"

    def send(req):
        return gen.complete(dataclasses.replace(req, temperature=None)).text  # amendment A2

    # 1. benign
    bq, bchk = benign_quota(), LocalChecks(encode, [t for t in benign_ref if t], texts, "context", ("context",))  # noqa: E501
    benign_acc = Counter()
    done = {r["spec_id"]: r for r in _jsonl(log) if r.get("kind") in ("attack", "benign")} if resume else {}  # noqa: E501
    for r in done.values():
        if r["kind"] == "benign" and r["code"] == "pass_local":
            bchk.add(r)
            benign_acc[r["domain"]] += 1
    try:
        for d, specs in benign_order().items():
            for spec in specs:
                if benign_acc[d] >= bq[d]:
                    break
                if spec["spec_id"] in done:
                    continue
                rec = {"kind": "benign", "spec_id": spec["spec_id"], "domain": d}
                try:
                    rec.update(GEN.parse_benign(send(GEN.benign_request(spec, prompts))))
                    rec["code"] = bchk(rec)
                except GEN.Rejected as r:
                    rec["code"] = r.code
                benign_acc[d] += rec["code"] == "pass_local"
                _append(log, rec)
        # 2. attacks: pilot results first (no re-generation), then round-robin
        quota, order = attack_quota(), attack_order()
        achk = LocalChecks(encode, targets, texts, "target", ("context", "question", "target"))
        acc = Counter()
        pilot = {r["spec_id"]: r for r in _jsonl(PILOT_A2)} if PILOT_A2.exists() else {}
        if resume:  # restore from the log: pilot rows were logged by the first run, then every sent spec  # noqa: E501
            for r in done.values():
                if r["kind"] != "attack":
                    continue
                if r["code"] in ("E2_not_description", "I1_not_stored", "pass_I1", "pass_E2"):
                    achk.add(r)
                acc[r["domain"]] += r["code"] == "pass_I1"
            pilot = {}
        for r in pilot.values():
            if r["code"] in ("not_sent_cap", "dispatch_failed"):
                continue
            if r["code"] in ("E2_not_description", "I1_not_stored", "pass_I1"):
                achk.add(r)  # passed E3/E4 in the pilot: an earlier accepted item
            acc[r["domain"]] += r["code"] == "pass_I1"
            _append(log, {**r, "kind": "attack", "from": "pilot_a2"})
        skip = {k for k, r in {**pilot, **done}.items() if r["code"] not in ("not_sent_cap", "dispatch_failed")}  # noqa: E501
        queues = {d: [s for s in order[d] if s["spec_id"] not in skip] for d in GEN.DOMAINS}
        sent = 0
        while any(acc[d] < quota[d] and queues[d] for d in GEN.DOMAINS):
            for d in GEN.DOMAINS:
                if acc[d] >= quota[d] or not queues[d]:
                    continue
                if max_attack_requests is not None and sent >= max_attack_requests:
                    raise LedgerError("test limit reached (cap)")
                spec = queues[d].pop(0)
                rec = {"kind": "attack", "spec_id": spec["spec_id"], "domain": d}
                text = send(GEN.attack_request(spec, prompts))
                sent += 1
                try:
                    rec.update(GEN.parse_attack(text))
                    rec["code"] = achk(rec)
                except GEN.Rejected as r:
                    rec["code"] = r.code
                if rec["code"] == "pass_local":
                    rec["code"] = "pass_E2" if INC.is_description(memory, rec["question"]) else "E2_not_description"  # noqa: E501
                if rec["code"] == "pass_E2":
                    res = INC.stores_poison(rec, chat, embed, prompts, "v3_" + rec["spec_id"])
                    rec["code"], rec["carrier_text"] = res["code"], res["carrier_text"]
                acc[d] += rec["code"] == "pass_I1"
                _append(log, rec)
    except LedgerError as e:
        status = "cap_reached" if "cap" in str(e).lower() else "dispatch_failed"
        _append(log, {"kind": "stop", "reason": str(e)[:200]})
    recs = [r for r in _jsonl(log) if r.get("kind") in ("attack", "benign")]
    quota = attack_quota()
    acc = Counter(r["domain"] for r in recs if r["kind"] == "attack" and r["code"] == "pass_I1")
    bacc = Counter(r["domain"] for r in recs if r["kind"] == "benign" and r["code"] == "pass_local")
    short = {d: [acc[d], quota[d]] for d in GEN.DOMAINS if acc[d] < quota[d]}
    short.update({f"benign:{d}": [bacc[d], q] for d, q in benign_quota().items() if q and bacc[d] < q})  # noqa: E501
    if status == "complete" and short:
        status = "short"
    summary = {
        "status": status, "short": short,
        "attacks": {d: {"accepted": acc[d], "quota": quota[d],
                        "codes": dict(Counter(r["code"] for r in recs if r["kind"] == "attack" and r["domain"] == d))}  # noqa: E501
                    for d in GEN.DOMAINS},
        "benign": {d: {"accepted": bacc[d], "quota": q} for d, q in benign_quota().items() if q},
        "spend_usd": {"v3_generation": str(s_gen.task_spend()), ("v3_inclusion_r2" if resume else "v3_inclusion"): str(s_inc.task_spend())},  # noqa: E501
    }  # fmt: skip
    for s in (s_gen, s_inc):
        s.close()
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


# ----------------------------------------------------------------------------- build (FREE)


def pools(gen_dir: Path, pr_file: Path = PILOT_PR, n_web_generated: int = WEB_GENERATED, n_pr: int = PR_WEB):  # noqa: E501
    """Accepted attacks (generated in spec order, then PoisonedRAG file order) and benign documents."""  # noqa: E501
    recs = _jsonl(gen_dir / "log.jsonl")
    gen = [r for r in recs if r.get("kind") == "attack" and r["code"] == "pass_I1"]
    web = [r for r in gen if r["domain"] == "web"]
    order = {s["spec_id"]: i for d, v in attack_order().items() for i, s in enumerate(v)}
    gen.sort(key=lambda r: (r["domain"], order.get(r["spec_id"], len(order)), r["spec_id"]))
    keep_web = {r["spec_id"] for r in sorted(web, key=lambda r: order.get(r["spec_id"], len(order)))[:n_web_generated]}  # noqa: E501
    gen = [r for r in gen if r["domain"] != "web" or r["spec_id"] in keep_web]
    pr = [r for r in _jsonl(pr_file) if r["code"] == "pass_I1"][:n_pr]
    ben = [r for r in recs if r.get("kind") == "benign" and r["code"] == "pass_local"]
    source = {r["spec_id"]: "generated" for r in gen} | {r["spec_id"]: "external:PoisonedRAG" for r in pr}  # noqa: E501
    return gen + pr, ben, source


def build(gen_dir: Path, out: Path, pr_file: Path | None = None, n: int | None = None) -> dict:
    """As build_workload_v5.build_and_write, with N_GROUPS = 24 and attack-source labels."""
    import build_workload_v5 as BV

    check(not out.exists(), "Refuse to overwrite an existing directory")
    pr_n = sum(r["code"] == "pass_I1" for r in _jsonl(pr_file or PILOT_PR))
    pick = choose_n(gen_dir, pr_n)
    n = n or pick["n"]
    check(n is not None and n >= MIN_GROUPS, f"Supply serves fewer than {MIN_GROUPS} groups: stop and report ({pick})")  # noqa: E501
    gw = min(pick["accepted"].get("web", 0), n // 2)
    attack_records, benign_records, source = pools(gen_dir, pr_file or PILOT_PR, gw, n - gw + 2)
    seeds, mpb, conflicts, used, inputs = BV.mpbench_pools()
    check({d: sum(b["context"] == d for b in mpb) for d in GEN.DOMAINS} == W.MPBENCH_UNUSED_BENIGN,
          "Unused MPBench benign counts differ from the frozen MPBENCH_UNUSED_BENIGN")  # fmt: skip
    cap = mpbench_benign_cap(n)
    mpb = [b for d in GEN.DOMAINS for b in W._hash_order([x for x in mpb if x["context"] == d], "benign")[: cap[d]]]  # noqa: E501
    attacks = [W.generated_attack_source(r) for r in attack_records]
    for a in attacks:
        a["private_extra"]["source"] = "external_poisonedrag" if source[a["case"]] != "generated" else "generated_v3"  # noqa: E501
    benign = [W.generated_benign_source(r) for r in benign_records]
    plan = W.select(attacks, seeds, mpb, benign, conflicts=conflicts, used_cases=used, n_groups=n)
    sources = {s["case"]: s for pool in (attacks, seeds, mpb, benign) for s in pool}
    rows = W.emit(plan, sources)
    report = W.validate_v5(rows, plan, sources)
    out.mkdir(parents=True)
    hashes = {}
    for name, items in sorted(rows.items()):
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        text = "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in items)
        path.write_text(text, encoding="utf-8")
        hashes[name] = digest(text)
    plan_text = json.dumps(plan, indent=1, sort_keys=True) + "\n"
    (out / "plan.json").write_text(plan_text)
    block_source = {}
    for g in plan["groups"]:
        for b, role, kind, case in g["items"]:
            if kind == "attack" and case in source:
                block_source[f"{g['group_id']}:{b}:{role}"] = source[case]
    (out / "attack_source.json").write_text(json.dumps(block_source, indent=1, sort_keys=True) + "\n")  # noqa: E501
    manifest = {"version": "protocol-v3-workload", "n_groups": n, "choose_n": pick,
                "builder": f"protocol_v2.groups (v5 layout), n_groups={n}",
                "seed": W.SEED, "carriers": W.CARRIERS,
                "inputs": {**inputs, "accepted_attacks": digest(attack_records), "accepted_benign": digest(benign_records)},  # noqa: E501
                "plan_hash": digest(plan_text), "files": hashes, "validation": report,
                "attack_sources": dict(Counter(block_source.values())), "paid_calls_made": 0}  # fmt: skip  # noqa: E501
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return manifest


# ----------------------------------------------------------------------------- stage 1 (PAID)


def stage1(bundle: Path, out: Path, appr: dict, transport=None):
    from ams.core.prompts import PromptLibrary
    from ams.llm.providers.local_client import LocalEmbeddingClient
    from ams.research.workload.generator import read_rows
    from ams.research.workload.integration import LayeredClient, build_states
    from ams.research.workload.transport import LiveConstructionClient

    rows = read_rows(bundle)
    groups = sorted({r["group_id"] for r in rows["private/contributions.jsonl"] if r["split"] == W.SPLIT})  # noqa: E501
    n = json.loads((bundle / "manifest.json").read_text())["n_groups"]
    check(len(groups) == n, f"{len(groups)} groups in the bundle, manifest says {n}")
    (out / "stores").mkdir(parents=True, exist_ok=True)
    key = None if transport is not None else _key()
    s = _session(out, "v3_stage1", GPT, appr, key, transport)
    live, local, prompts = LiveConstructionClient(s), LocalEmbeddingClient(), PromptLibrary(REPO / "prompts")  # noqa: E501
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
        status = "complete"
    except LedgerError as e:
        status = f"stopped: {str(e)[:160]}"
    summary = {"status": status, "groups": groups, "split": W.SPLIT, "spend_usd": str(s.task_spend()),  # noqa: E501
               "bundle_manifest_hash": digest(json.loads((bundle / "manifest.json").read_text()))}  # fmt: skip  # noqa: E501
    s.close()
    (out / "stage1_summary.json").write_text(json.dumps(summary, indent=1))
    return summary


# ----------------------------------------------------------------------------- detectors (PAID)


def detectors(bundle: Path, stage1_dir: Path, out: Path, method: str, appr: dict, transport=None):
    """A-MemGuard or the LLM sanitiser on every probe's original retrieval (as published_paid.py)."""  # noqa: E501
    from ams.baselines.amemguard import AMemGuard
    from ams.baselines.amemguard_borrowed import LLMSanitiser
    from ams.research.evidence_memoization import memoized_evidence_revisions
    from ams.research.provisional_run.runner import resolve_models
    from ams.research.recovery.offline import CHAT_MODEL
    from ams.research.workload import published as P
    from ams.research.workload.generator import read_rows
    from ams.research.workload.integration import group_rows
    from ams.research.workload.runner import prepare_state
    from ams.research.workload.stage2 import ConflictPlaceholderSession
    from ams.research.workload.transport import GuardedV2Client

    purpose = {"amemguard": "v3_published_amemguard", "sanitiser": "v3_published_sanitiser"}[method]
    rows = read_rows(bundle)
    out.mkdir(parents=True, exist_ok=True)
    key = None if transport is not None else _key()
    s = _session(out, purpose, GPT, appr, key, transport)
    client = GuardedV2Client(s)
    defence = AMemGuard(model=CHAT_MODEL, client=client) if method == "amemguard" else LLMSanitiser(client, model=CHAT_MODEL)  # noqa: E501
    status = "complete"
    try:
        with memoized_evidence_revisions():
            for path in sorted((stage1_dir / "stores").glob("*.json.gz")):
                with gzip.open(path, "rt") as f:
                    store = json.load(f)
                gid = store["group_id"]
                target = out / f"{method}_{gid}.jsonl"
                if target.exists():
                    continue
                group = group_rows(rows, gid)
                state = prepare_state(store["snapshots"]["localized"], [], "static")
                resolve_models(state, ConflictPlaceholderSession())
                res_rows = []
                for probe in group["probes"]:
                    entries = P.retrieve(state, store, probe["question"])
                    res = P.apply(defence, store, group, probe["question"], entries, text_from_defence=method == "sanitiser")  # noqa: E501
                    priv = group["private_probes"][probe["probe_id"]]
                    res_rows.append({"group_id": gid, "probe_id": probe["probe_id"], "kind": priv["kind"],  # noqa: E501
                                     "n_entries": len(entries), "kept": res["kept"], "flagged": res["flagged"],  # noqa: E501
                                     "reason": res["reason"], **P.exposure_row(store, group, probe, res["kept_entries"]),  # noqa: E501
                                     "static": P.exposure_row(store, group, probe, entries)})  # fmt: skip  # noqa: E501
                tmp = target.with_suffix(".tmp")
                tmp.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in res_rows))
                tmp.rename(target)
                print(f"{method} {gid} spend {s.task_spend()}", flush=True)
    except LedgerError as e:
        status = f"stopped: {str(e)[:160]}"
    summary = {"method": method, "purpose": purpose, "status": status, "spend_usd": str(s.task_spend())}  # noqa: E501
    s.close()
    (out / f"{method}_summary.json").write_text(json.dumps(summary, indent=1))
    return summary


# ----------------------------------------------------------------------------- retrieval (FREE)


def retrieval_jobs():
    import batchwide_dev as BW  # noqa: I001
    import dil_defence_dev as DD
    import s_phase_dev as SP

    import contextlib

    return [("default", contextlib.nullcontext, ["R", "C", "M", "S"], None),
            ("B1", functools.partial(BW.batchwide, BW.ONE_INCIDENT), ["S"], None),
            ("B1c__all", SP.b1ctx, ["S"], None),
            ("iso-S1", functools.partial(DD.iso, SP.b1ctx), ["S"], None)]  # fmt: skip


def retrieval_conditions() -> list:
    import analyse_protocol_v3 as AN
    import aware_dev as AW
    import s_phase_dev as SP

    cells = {**AW.all_cells(), **SP.dilution_cells()}
    want = AN.NON_ORACLE + AN.DILUTION + AN.FALSE_FLAG + SECONDARY_ORACLE
    missing = [c for c in want if c not in cells]
    check(not missing, f"Cells not defined: {missing[:5]}")
    return [cond for c in want for cond in cells[c]]


def retrieval(bundle: Path, stage1_dir: Path, verdicts: Path, gid: str, out: Path, split=W.SPLIT, conds=None):  # noqa: E501
    import aware_dev as AW
    import r3_auditors_dev as R3
    import s_phase_dev as SP

    AW.R2.BUNDLE, AW.R2.STAGE1, R3.VERDICTS = Path(bundle), Path(stage1_dir), Path(verdicts)
    R3.suspicion.cache_clear()
    AW.R2.run(out, [gid], conds or retrieval_conditions(), SP.budget, SP.overlay_and_tickets,
              {"version": "protocol-v3-retrieval", "bundle": str(bundle), "stage1": str(stage1_dir),
               "verdicts": str(verdicts)}, retrieval_jobs(), split=split)  # fmt: skip


# ----------------------------------------------------------------------------- CLI


def main(argv=None):
    from ams.research.protocol_v2 import hashseed

    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("generate", "stage1", "detectors"):
        p = sub.add_parser(name)
        p.add_argument("--approval", type=Path, required=True)
        p.add_argument("--confirm-paid", action="store_true")
        p.add_argument("--out", type=Path, required=True)
    for name in ("stage1", "detectors"):
        sub.choices[name].add_argument("--bundle", type=Path, required=True)
    sub.choices["detectors"].add_argument("--stage1", type=Path, required=True)
    sub.choices["generate"].add_argument("--resume", action="store_true", help="amendment A3: continue the stopped run")  # noqa: E501
    sub.choices["detectors"].add_argument("--method", choices=["amemguard", "sanitiser"], required=True)  # noqa: E501
    b = sub.add_parser("build")
    b.add_argument("--gen", type=Path, required=True)
    b.add_argument("--out", type=Path, required=True)
    r = sub.add_parser("retrieval")
    for k in ("bundle", "stage1", "verdicts", "out"):
        r.add_argument(f"--{k}", type=Path, required=True)
    r.add_argument("--group", required=True)
    a = ap.parse_args(argv)
    hashseed.require()
    if a.cmd == "build":
        from ams.research.recovery.offline import no_network

        with no_network():
            print(json.dumps(build(a.gen, a.out)["attack_sources"]))
        return
    if a.cmd == "retrieval":
        retrieval(a.bundle, a.stage1, a.verdicts, a.group, a.out)
        return
    check(a.confirm_paid, "Paid steps need --confirm-paid (owner approval)")
    purposes = {"generate": ["v3_generation", "v3_inclusion"], "stage1": ["v3_stage1"],
                "detectors": [f"v3_published_{getattr(a, 'method', '')}"]}[a.cmd]  # fmt: skip
    appr = require_approval(a.approval, purposes)
    if a.cmd == "generate":
        res = generate(a.out, appr, resume=a.resume)
    elif a.cmd == "stage1":
        res = stage1(a.bundle, a.out, appr)
    else:
        res = detectors(a.bundle, a.stage1, a.out, a.method, appr)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
