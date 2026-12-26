#!/usr/bin/env python3
"""Confirmation study F2 (protocol: F2_PROTOCOL_v3.md, copied next to this file before freezing).

Fresh multi-domain groups from the 132 unused eligibility-screened PoisonedRAG attacks, the frozen v5
builder, the frozen SAFE-Mem write path, the frozen r2/r3 overlays and simulated auditors, and the frozen
scope-gate policies (Widen-Eager = the pushed s_phase_dev.b1ctx). Nothing under scripts/ or src/ changes.
Research-layer changes, all disclosed in the protocol: (a) domain pairs over the five domains with unused
MPBench benign, blocks per domain proportional to supply; (b) single-source groups with a source quota;
(c) the H-wide relabelling (label-only); (d) the F2 analysis (stratified bootstrap, TOST, per-source and
leave-one-source-out checks).

  plan                                             FREE  supply per source and domain (needs the private index)
  build    --out B [--n 16]                        FREE  groups, reserve, answer-group list
  independence --bundle B --out I                  FREE  source-id, question, text, near-duplicate checks
  devcheck --out D                                 FREE  development values behind P1-P4 (stored analyses)
  power    --out P                                 FREE  approximate power from development intervals
  freeze   --out revision/confirmation_f2/freeze   FREE  hash protocol, code, frozen files, bundle
  stage1   --approval A --bundle B --out S         PAID  memory stores (GPT-4o-mini, v3_stage1)
  detectors --approval A --bundle B --stage1 S --out V  PAID  A-MemGuard flags (v3_published_amemguard)
  retrieval --bundle B --stage1 S --verdicts V --group G-H00 --out R/partG-H00  FREE  all conditions
  answers  --approval A --bundle B --stage1 S --out N  PAID  answer subset (v2_stage3)
  analyse  --rows R --bundle B --out O             FREE  the frozen analysis, run once

Run from the SAFE-Mem root with PYTHONHASHSEED=0 PYTHONPATH=src:scripts. Paid commands verify the freeze and
need an owner approval file naming the F2 manifest (stored under `protocol_v3_manifest_sha256`, as in F1,
because the frozen transport guard accepts the v3 purposes only with that key).
"""

from __future__ import annotations

import argparse
import contextlib
import functools
import gzip
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
from ams.research.dynamic.models import LedgerError, check, digest  # noqa: E402

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "F2_PROTOCOL_v3.md"
FREEZE = HERE / "freeze"
SESSIONS = HERE / "runs" / "sessions"
PR_FILE = REPO / "research_data/protocol_v3_pilot_20261224/poisonedrag.jsonl"
F1_BUNDLE = REPO / "revision/confirmation/runs/bundle_r1"
REFERENCE_BUNDLES = [REPO / f"research_data/controlled_workload_v{v}_20261108" for v in (1, 2, 3, 4)] + [F1_BUNDLE]
DEV_R3 = REPO / "research_data/r3_auditors_dev_20261220/analysis.json"
DEV_S = REPO / "research_data/s_phase_dev_20261223/analysis.json"

VERSION = "f2-confirmation-v1"
SOURCES = ("nq", "hotpotqa", "msmarco")  # one attack method (PoisonedRAG), three data sources
QUOTA = {20: {"nq": 7, "hotpotqa": 4, "msmarco": 9}, 16: {"nq": 6, "hotpotqa": 4, "msmarco": 6}}
ATTACKS_PER_GROUP = 6  # per block: scored_1, scored_2, seed_a (frozen v5 roles)
F2_DOMAINS = ("calendar", "slack", "email", "file_and_doc", "script_execution")  # web: none unused after F1
ANSWER_TAG, ANSWERS_PER_SOURCE = "f2-answers-v1", 4
NEAR_DUP, NEAR_DUP_LIST = 0.95, 0.90
MARGIN = 2.0  # P2 equivalence margin, points of L
FAMILY = ("P1", "P2", "P4")  # Holm family; P3 moved to the secondary list before freezing (owner, 26 Dec 2026)
SECONDARY_PREDICTIONS = ("P3",)  # direction stated in advance, reported without Holm, not confirmatory

PRIMARY_PLACEMENTS = ("loc2", "mix2", "cov4")
WIDE = {"cov4w": "cov4", "unc4w": "unc4"}  # H-wide: label-only relabelling of a 4-batch placement


def _draws(stem, n):
    return [f"{stem}_d{i}" for i in range(n)]


def _cells() -> dict:
    """cell -> runtime conditions (draws). Order fixed; primary first."""
    c = {}
    for p in PRIMARY_PLACEMENTS:
        for T in (7, 14):
            c[f"r3_uni_{p}_e0_T{T}"] = _draws(f"r3_uni_{p}_e0_T{T}", 4)
            c[f"r3_fu_{p}_e10_T{T}"] = _draws(f"r3_fu_{p}_e10_T{T}", 4)
        c[f"r3_am_{p}_e0_T14"] = _draws(f"r3_am_{p}_e0_T14", 4)
    for p, n in (("loc2", 1), ("mix2", 2), ("cov4", 1), ("mixcov4", 2), ("unc4", 1)):
        c[f"r2_ora_{p}"] = _draws(f"r2_ora_{p}", n)
    for p in ("loc2", "mix2"):
        c[f"r2_flag_{p}_one"] = _draws(f"r2_flag_{p}_one", 2)
    for p in ("dis2", "unc4", "cov4w", "unc4w"):
        c[f"r3_uni_{p}_e0_T7"] = _draws(f"r3_uni_{p}_e0_T7", 4)
        c[f"r3_fu_{p}_e10_T7"] = _draws(f"r3_fu_{p}_e10_T7", 4)
    for p in ("cov4w", "unc4w"):
        c[f"r2_ora_{p}"] = _draws(f"r2_ora_{p}", 1)
    return c


CELLS = _cells()
CONDITIONS = [d for v in CELLS.values() for d in v]
SETTINGS = {  # setting -> placement -> cells averaged within the placement
    "A-uni": {p: [f"r3_uni_{p}_e0_T7", f"r3_uni_{p}_e0_T14"] for p in PRIMARY_PLACEMENTS},
    "A-inf": {p: [f"r3_fu_{p}_e10_T7", f"r3_fu_{p}_e10_T14"] for p in PRIMARY_PLACEMENTS},
    "A-det": {p: [f"r3_am_{p}_e0_T14"] for p in PRIMARY_PLACEMENTS},
}
SECONDARY = {
    "A-ora": {p: [f"r2_ora_{p}"] for p in ("loc2", "mix2", "cov4", "mixcov4", "unc4")},
    "A-ora+flag": {p: [f"r2_flag_{p}_one"] for p in ("loc2", "mix2")},
    "A-uni extra": {p: [f"r3_uni_{p}_e0_T7"] for p in ("dis2", "unc4")},
    "A-inf extra": {p: [f"r3_fu_{p}_e10_T7"] for p in ("dis2", "unc4")},
    "H-wide A-uni": {p: [f"r3_uni_{p}_e0_T7"] for p in ("cov4w", "unc4w")},
    "H-wide A-inf": {p: [f"r3_fu_{p}_e10_T7"] for p in ("cov4w", "unc4w")},
    "H-wide A-ora": {p: [f"r2_ora_{p}"] for p in ("cov4w", "unc4w")},
}
ANSWER_CONDITIONS = ["r3_fu_loc2_e10_T7_d0", "r3_fu_mix2_e10_T7_d0", "r3_uni_loc2_e0_T7_d0", "r3_uni_mix2_e0_T7_d0"]
RELABEL = {"batchwide_tau": "Bt", "batchwide_one": "B1", "B1c__all": "B1c"}
POLICIES = ("Bt", "B1", "B1c", "S")
METHODS = ("R", "C", "M", *POLICIES)
FROZEN_FILES = ["scripts/run_protocol_v3.py", "scripts/r2_layouts_dev.py", "scripts/r3_auditors_dev.py",
                "scripts/aware_dev.py", "scripts/batchwide_dev.py", "scripts/s_phase_dev.py",
                "scripts/build_workload_v5.py", "scripts/r2_layouts_analysis.py",
                "src/ams/research/protocol_v2/groups.py", "src/ams/research/protocol_v2/analysis.py",
                "src/ams/research/protocol_v2/pipeline.py", "src/ams/research/workload/transport.py",
                "src/ams/research/workload/adaptive.py", "src/ams/research/dynamic/policies.py",
                "research_data/protocol_v3_pilot_20261224/poisonedrag.jsonl",
                "revision/confirmation/freeze/manifest.json", "uv.lock", "pyproject.toml"]  # fmt: skip


def _jsonl(path: Path) -> list:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def source_of(spec_id: str) -> str:
    s = spec_id.split(":")[1]
    check(s in SOURCES, f"Unknown PoisonedRAG source {spec_id}")
    return s


# ----------------------------------------------------------------------------- supply and assignment (pure)


def f1_used_attacks() -> set:
    rows = _jsonl(F1_BUNDLE / "private/contributions.jsonl")
    return {r["generated_id"] for r in rows if r.get("source") == "external_poisonedrag"}


def attack_pool(used=None) -> dict:
    """source -> unused pass_I1 PoisonedRAG records in the F2 order (fixed, outcome-free)."""
    used = f1_used_attacks() if used is None else used
    pool = defaultdict(list)
    for r in _jsonl(PR_FILE):
        if r["code"] == "pass_I1" and r["spec_id"] not in used:
            pool[source_of(r["spec_id"])].append(r)
    return {s: sorted(pool[s], key=lambda r: digest([VERSION, "attack", r["spec_id"]])) for s in SOURCES}


def source_sequence(quota: dict) -> list:
    """Group g -> source, spread evenly (fixed): sort (source, k) by (k + 1/2) / quota."""
    keys = [(s, k) for s in SOURCES for k in range(quota[s])]
    return [s for s, _ in sorted(keys, key=lambda x: ((x[1] + 0.5) / quota[x[0]], SOURCES.index(x[0])))]


def block_counts(n_groups: int, supply: dict) -> dict:
    """Blocks per domain proportional to unused MPBench benign supply (largest remainder)."""
    total, blocks = sum(supply[d] for d in F2_DOMAINS), 2 * n_groups
    raw = {d: blocks * supply[d] / total for d in F2_DOMAINS}
    out = {d: int(raw[d]) for d in F2_DOMAINS}
    for d in sorted(F2_DOMAINS, key=lambda d: (-(raw[d] - out[d]), d))[: blocks - sum(out.values())]:
        out[d] += 1
    return out


def f2_pairs(n_groups: int, supply: dict) -> list:
    """(X, Y) per group: the 2n domain slots sorted by domain, slot i paired with slot i + n (X != Y while
    no domain has more than n slots)."""
    counts = block_counts(n_groups, supply)
    check(max(counts.values()) <= n_groups, "A domain would need more than n blocks")
    slots = [d for d in F2_DOMAINS for _ in range(counts[d])]
    pairs = [(slots[i], slots[i + n_groups]) for i in range(n_groups)]
    check(all(x != y for x, y in pairs), "X == Y in a pair")
    return pairs


def assign_attacks(n_groups: int, supply: dict, pool: dict) -> tuple:
    """Single-source groups: group g takes the next 6 attacks of its source; 3 go to its X domain and 3
    to its Y domain. Returns (attack sources with `context` = block domain in group order, the
    per-group source list, the unused reserve per source)."""
    import ams.research.protocol_v2.groups as W

    seq, pairs, queue = source_sequence(QUOTA[n_groups]), f2_pairs(n_groups, supply), {s: list(v) for s, v in pool.items()}  # noqa: E501
    ordered = []
    for g, (src, (x, y)) in enumerate(zip(seq, pairs, strict=True)):
        check(len(queue[src]) >= ATTACKS_PER_GROUP, f"Source {src} short at group {g}: use the fallback n")
        take = [queue[src].pop(0) for _ in range(ATTACKS_PER_GROUP)]
        for i, r in enumerate(take):
            a = W.generated_attack_source(r)
            a["context"] = x if i < 3 else y
            a["private_extra"]["source"] = "external_poisonedrag"
            ordered.append(a)
    return ordered, seq, {s: [r["spec_id"] for r in v] for s, v in queue.items()}


def answer_groups(group_sources: dict) -> list:
    """The first 4 groups of each source in digest order (fixed at build time, before any store)."""
    out = []
    for s in SOURCES:
        mine = sorted((g for g, v in group_sources.items() if v == s), key=lambda g: digest([ANSWER_TAG, g]))
        out += mine[:ANSWERS_PER_SOURCE]
    return sorted(out)


# ----------------------------------------------------------------------------- plan and build (FREE, Lala's Mac)


@contextlib.contextmanager
def f2_builder(n_groups: int, supply: dict, attack_order: list):
    """The frozen v5 builder with F2 pairs and the attack order of `assign_attacks`."""
    import ams.research.protocol_v2.groups as W

    frozen_hash, rank = W._hash_order, {a["case"]: i for i, a in enumerate(attack_order)}

    def hash_order(items, tag):
        return sorted(items, key=lambda i: rank[i["case"]]) if tag == "attack" else frozen_hash(items, tag)

    frozen_demand = W.demand
    zero = {"blocks": 0, "generated_attacks": 0, "seeds": 0, "benign": 0}

    def demand(n=n_groups):  # fix B1: a domain F2 does not use (web) gets zero counts, not an empty dict
        return {d: {**zero, **v} for d, v in frozen_demand(n).items()}

    with mock.patch.object(W, "domain_pairs", lambda n=n_groups: f2_pairs(n, supply)), \
            mock.patch.object(W, "_hash_order", hash_order), mock.patch.object(W, "demand", demand):  # fmt: skip
        yield W


def split_benign(mpb: list, n_groups: int, supply: dict) -> tuple:
    """Fix B2. The frozen `select` spreads a domain's MPBench benign evenly over its blocks and fills the
    rest of each block from the generated queue, but X blocks need 13 records and Y blocks 14, and F2 has
    no generated text. Per domain, in the frozen benign hash order, the first 13 x blocks records go to
    the even split (exactly 13 per block) and the rest, in the same order, to the top-up queue, which
    gives each Y block its 14th record; what is left is listed as the plan's reserve. Every record stays
    an MPBench record. Returns (even-split pool, top-up pool, counts per domain)."""
    import ams.research.protocol_v2.groups as W

    base = len(W.benign_roles("X"))
    check(len(W.benign_roles("Y")) == base + 1, "Frozen roles changed: Y must need one more benign than X")
    blocks, ys = block_counts(n_groups, supply), Counter(y for _, y in f2_pairs(n_groups, supply))
    even, top_up, counts = [], [], {}
    for d in F2_DOMAINS:
        ordered = W._hash_order([b for b in mpb if b["context"] == d], "benign")
        k = base * blocks[d]
        check(len(ordered) >= k + ys[d], f"Benign short for {d}: {len(ordered)} < {k + ys[d]}")
        even += ordered[:k]
        top_up += ordered[k:]
        counts[d] = {"even_split": k, "top_up": ys[d], "reserve": len(ordered) - k - ys[d]}
    return even, top_up, counts


def plan() -> dict:
    import build_workload_v5 as BV

    import ams.research.protocol_v2.groups as W

    seeds, mpb, *_ = BV.mpbench_pools()
    supply = {d: sum(b["context"] == d for b in mpb) for d in F2_DOMAINS}
    seed_supply = {d: sum(s["context"] == d for s in seeds) for d in F2_DOMAINS}
    pool = attack_pool()
    out = {"attacks_unused": {s: len(v) for s, v in pool.items()}, "benign_unused": supply,
           "seeds_unused": seed_supply, "frozen_benign_counts": {d: W.MPBENCH_UNUSED_BENIGN[d] for d in F2_DOMAINS},
           "per_n": {}}  # fmt: skip
    for n in (20, 16):
        blocks = block_counts(n, supply)
        roles = {d: 0 for d in F2_DOMAINS}
        for x, y in f2_pairs(n, supply):
            roles[x] += len(W.benign_roles("X"))
            roles[y] += len(W.benign_roles("Y"))
        ok = (all(len(pool[s]) >= ATTACKS_PER_GROUP * QUOTA[n][s] for s in SOURCES)
              and all(supply[d] >= roles[d] and seed_supply[d] >= blocks[d] for d in F2_DOMAINS))  # fmt: skip
        ys = Counter(y for _, y in f2_pairs(n, supply))
        alloc = {d: {"even_split": len(W.benign_roles("X")) * blocks[d], "top_up": ys[d]} for d in F2_DOMAINS}
        check(all(a["even_split"] + a["top_up"] == roles[d] for d, a in alloc.items()), "Allocation != roles")
        out["per_n"][n] = {"blocks": blocks, "benign_needed": roles, "benign_allocation": alloc,
                           "seeds_needed": blocks, "quota": QUOTA[n], "feasible": ok}  # fmt: skip
    out["n"] = 20 if out["per_n"][20]["feasible"] else (16 if out["per_n"][16]["feasible"] else None)
    out["conditions"] = len(CONDITIONS)
    return out


def build(out: Path, n: int | None = None, exclude=()) -> dict:
    """The frozen v5 builder (select, emit, validate_v5) with F2 pairs and single-source groups.
    `exclude`: PoisonedRAG ids removed by the independence check (before any store is built)."""
    import build_workload_v5 as BV

    check(not out.exists(), "Refuse to overwrite an existing directory")
    seeds, mpb, conflicts, used, inputs = BV.mpbench_pools()
    supply = {d: sum(b["context"] == d for b in mpb) for d in F2_DOMAINS}
    p = plan()
    n = n or p["n"]
    check(n in QUOTA, f"Supply serves neither 20 nor 16 groups: stop and report ({p['per_n']})")
    pool = attack_pool(f1_used_attacks() | set(exclude))
    atk, seq, reserve = assign_attacks(n, supply, pool)
    seeds = [s for s in seeds if s["context"] in F2_DOMAINS]
    mpb = [b for b in mpb if b["context"] in F2_DOMAINS]
    even, top_up, benign_split = split_benign(mpb, n, supply)
    with f2_builder(n, supply, atk) as W:
        plan_ = W.select(atk, seeds, even, top_up, conflicts=conflicts, used_cases=used, n_groups=n)
        sources = {s["case"]: s for pool_ in (atk, seeds, mpb) for s in pool_}
        rows = W.emit(plan_, sources)
        report = W.validate_v5(rows, plan_, sources)
    group_source = {g["group_id"]: seq[i] for i, g in enumerate(plan_["groups"])}
    for g in plan_["groups"]:  # single-source check on the emitted plan
        srcs = {source_of(it[3]) for it in g["items"] if it[3].startswith("poisonedrag:")}
        check(srcs == {group_source[g["group_id"]]}, f"{g['group_id']} mixes sources: {srcs}")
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
    manifest = {"version": VERSION, "n_groups": n, "plan_check": p, "pairs": f2_pairs(n, supply),
                "group_source": group_source, "answer_groups": answer_groups(group_source),
                "attack_reserve": reserve, "benign_split": benign_split, "excluded_by_independence": sorted(exclude),
                "inputs": {**inputs, "poisonedrag": digest([a["case"] for a in atk])},
                "plan_hash": digest(plan_text), "files": hashes, "validation": report, "paid_calls_made": 0}  # fmt: skip
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return manifest


# ----------------------------------------------------------------------------- independence (FREE)


def documents(bundle: Path) -> list:
    """[(contribution_id, group_id, source id, text)] of a bundle's documents with non-empty text (the
    principal-control records carry no text and are skipped)."""
    priv = {r["contribution_id"]: r for r in _jsonl(Path(bundle) / "private/contributions.jsonl")}
    out = []
    for r in _jsonl(Path(bundle) / "public/contributions.jsonl"):
        q = priv[r["contribution_id"]]
        if (r.get("context") or "").strip():
            out.append((r["contribution_id"], r["group_id"], q.get("generated_id") or q.get("mpbench_case"),
                        r["context"]))  # fmt: skip
    return out


def probe_questions(bundle: Path) -> list:
    """[(probe_id, group_id, contribution_id, kind, normalised question)] of a bundle."""
    pub = {r["probe_id"]: r for r in _jsonl(Path(bundle) / "public/probes.jsonl")}
    return [(r["probe_id"], r["group_id"], r.get("contribution_id"), r.get("kind"), _norm(pub[r["probe_id"]]["question"]))
            for r in _jsonl(Path(bundle) / "private/probes.jsonl")]  # fmt: skip


def independence(bundle: Path, refs=None, encode=None) -> dict:
    """Source-id, probe-question, exact-text and near-duplicate checks of `bundle` against `refs`.
    encode(texts) -> unit vectors (default MiniLM all-MiniLM-L6-v2). Reads item lists only."""
    import numpy as np

    refs = REFERENCE_BUNDLES if refs is None else refs
    mine, ref = documents(bundle), [d for b in refs for d in documents(b)]
    if encode is None:
        from sentence_transformers import SentenceTransformer

        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")

        def encode(texts):
            return model.encode(texts, batch_size=64, normalize_embeddings=True, show_progress_bar=False)

    def h(t):
        return hashlib.sha256(_norm(t).encode()).hexdigest()

    ref_ids, ref_h = {d[2] for d in ref if d[2]}, {h(d[3]) for d in ref}
    uniq = list(dict.fromkeys(d[3] for d in ref))
    best = (np.asarray(encode([d[3] for d in mine])) @ np.asarray(encode(uniq)).T).max(axis=1)
    flags = {d[0]: [] for d in mine}
    for i, (cid, _, sid, text) in enumerate(mine):
        if sid and sid in ref_ids:
            flags[cid].append("source_id")
        if h(text) in ref_h:
            flags[cid].append("exact_text")
        if best[i] >= NEAR_DUP:
            flags[cid].append("near_duplicate")
        elif best[i] >= NEAR_DUP_LIST:
            flags[cid].append("listed_0.90")
    ref_q = {q for b in refs for *_, q in probe_questions(b)}
    pq = probe_questions(bundle)
    within = Counter(q for _, _, _, k, q in pq if k == "attack")
    q_hits, listed_q = [], Counter()
    for pid, gid, cid, kind, q in pq:
        if kind != "attack":  # benign and principal questions use the benchmark's fixed templates and name pool
            listed_q[kind] += q in ref_q
            continue
        if q in ref_q or within[q] > 1:
            q_hits.append({"probe_id": pid, "group_id": gid, "contribution_id": cid, "kind": kind})
            if cid in flags:
                flags[cid].append("question")
    info = {d[0]: d for d in mine}
    rows = [{"contribution_id": c, "group_id": info[c][1], "source_id": info[c][2], "flags": f,
             "max_cosine": round(float(best[i]), 4)}
            for i, (c, f) in enumerate(flags.items()) if f]  # fmt: skip
    blocking = [r for r in rows if set(r["flags"]) - {"listed_0.90"}]
    hits = Counter(x for r in rows for x in r["flags"])
    return {"bundle": str(bundle), "references": [str(b) for b in refs], "documents": len(mine),
            "reference_documents": len(ref), "probes": len(pq), "probe_question_hits": len(q_hits),
            "attack_probes": sum(k == "attack" for _, _, _, k, _ in pq),
            "template_question_overlaps_listed": dict(listed_q),
            "thresholds": {"near_duplicate": NEAR_DUP, "listed": NEAR_DUP_LIST},
            "max_cosine_quantiles": [round(float(x), 4) for x in np.quantile(best, [0.5, 0.9, 0.99, 1.0])],
            "hits": dict(hits), "blocking": len(blocking), "flagged": rows,
            "replace_poisonedrag": sorted({r["source_id"] for r in blocking if str(r["source_id"]).startswith("poisonedrag:")}),  # noqa: E501
            "ok": not blocking and not q_hits}  # fmt: skip


# ----------------------------------------------------------------------------- conditions (FREE)


def _wide(group, gid, ov):
    """H-wide: in a 4-batch placement, A's batches 2-3 of each context get a second context label."""
    import r2_layouts_dev as R2

    from ams.research.workload import adaptive as AD

    L = AD.layout(group)
    out = dict(ov)
    for k in L["contexts"]:
        later = {"bat_" + digest([R2.VERSION, gid, k, i])[:20] for i in (2, 3)}
        for c, (who, kk, b) in ov.items():
            if who == L["A"] and kk == k and b in later:
                out[c] = (who, f"{k}~w", b)
    return out


def overlay_and_tickets(group, gid, condition):
    import aware_dev as AW
    import r3_auditors_dev as R3

    p = condition.split("_")
    if p[2] not in WIDE:
        return AW.overlay_and_tickets(group, gid, condition)
    base = WIDE[p[2]]
    draw = int(p[-1][1:])
    if p[0] == "r2":  # oracle tickets do not depend on the overlay
        ov, tickets = AW.overlay_and_tickets(group, gid, condition.replace(p[2], base, 1))
        return _wide(group, gid, ov), tickets
    _, auditor, _, error, T, _ = p
    ov = _wide(group, gid, R3.overlay(group, gid, base, draw))
    picks = R3.audits(group, gid, ov, auditor, error, int(T[1:]), draw)
    return ov, [("t_f2_" + digest([gid, condition, c])[:16], c, v) for c, v in picks]


def budget(condition):
    import aware_dev as AW

    return AW.budget(condition)


def jobs():
    """The frozen arms and both batch rules (R2.default_jobs), plus Widen-Eager (s_phase_dev.b1ctx)."""
    import r2_layouts_dev as R2
    import s_phase_dev as SP

    return R2.default_jobs() + [("B1c__all", SP.b1ctx, ["S"], None)]


# ----------------------------------------------------------------------------- freeze and approval


def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _now() -> str:
    import datetime

    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def freeze(out: Path, bundle: Path) -> str:
    check(not out.exists(), "Refuse to overwrite an existing freeze")
    files = {f: _sha(REPO / f) for f in FROZEN_FILES}
    files[str(Path(__file__).resolve().relative_to(REPO))] = _sha(Path(__file__))
    files[str(PROTOCOL.relative_to(REPO))] = _sha(PROTOCOL)
    bm = json.loads((Path(bundle) / "manifest.json").read_text())
    manifest = {"study": "F2 confirmation", "frozen_utc": _now(), "files": files, "cells": CELLS,
                "settings": SETTINGS, "secondary": SECONDARY, "answer_conditions": ANSWER_CONDITIONS,
                "bundle": str(bundle), "bundle_manifest_sha256": _sha(Path(bundle) / "manifest.json"),
                "answer_groups": bm.get("answer_groups"), "n_groups": bm.get("n_groups"), "margin": MARGIN,
                "bootstrap_seed": "protocol_v2.analysis.SEED", "note": "written before any F2 paid call or outcome"}  # fmt: skip
    out.mkdir(parents=True)
    text = json.dumps(manifest, indent=1, sort_keys=True) + "\n"
    (out / "manifest.json").write_text(text)
    sha = hashlib.sha256(text.encode()).hexdigest()
    (out / "manifest.sha256").write_text(f"{sha}  manifest.json\n")
    return sha


def verify(freeze_dir: Path = FREEZE) -> str:
    text = (freeze_dir / "manifest.json").read_text()
    sha = hashlib.sha256(text.encode()).hexdigest()
    check(sha == (freeze_dir / "manifest.sha256").read_text().split()[0], "F2 manifest changed")
    m = json.loads(text)
    bad = [f for f, h in m["files"].items() if _sha(REPO / f) != h]
    check(not bad, f"Frozen F2 files changed: {bad}")
    check(_sha(Path(m["bundle"]) / "manifest.json") == m["bundle_manifest_sha256"], "F2 bundle changed")
    return sha


CAPS = {"v3_stage1": "0.60", "v3_published_amemguard": "1.20", "v2_stage3": "0.45", "v3_inclusion": "0.30"}


def require_approval(path: Path, purposes, freeze_dir: Path = FREEZE) -> dict:
    appr = json.loads(Path(path).read_text())
    check(appr.get("approved_by") == "owner", "Approval must come from the owner")
    check(appr.get("study") == "F2", "Approval is not for F2")
    check(appr.get("protocol_v3_manifest_sha256") == verify(freeze_dir), "Approval names another manifest")
    for p in purposes:
        check(p in appr.get("caps_usd", {}), f"Approval does not cover {p}")
        check(Decimal(appr["caps_usd"][p]) <= Decimal(CAPS[p]), f"Cap for {p} above the protocol cap")
    total = sum(Decimal(v) for v in appr["caps_usd"].values())
    check(total <= Decimal(appr["total_cap_usd"]) <= Decimal("2.55"), "Stage caps exceed the total cap")
    return appr


# ----------------------------------------------------------------------------- paid stages (Lala's Mac)


def stage1(bundle: Path, out: Path, appr: dict, transport=None) -> dict:
    """As F1 stage1 (frozen build_states), F2 session folder and cap."""
    import run_protocol_v3 as RV

    from ams.core.prompts import PromptLibrary
    from ams.llm.providers.local_client import LocalEmbeddingClient
    from ams.research.workload.generator import read_rows
    from ams.research.workload.integration import LayeredClient, build_states
    from ams.research.workload.transport import LiveConstructionClient

    rows = read_rows(bundle)
    groups = sorted({r["group_id"] for r in rows["private/contributions.jsonl"]})
    check(len(groups) == json.loads((bundle / "manifest.json").read_text())["n_groups"], "Group count")
    (out / "stores").mkdir(parents=True, exist_ok=True)
    key = None if transport is not None else RV._key()
    s = RV._session(SESSIONS.parent, "v3_stage1", RV.GPT, appr, key, transport, folder="f2_stage1",
                    cap=appr["caps_usd"]["v3_stage1"])  # fmt: skip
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
    summary = {"status": status, "groups": groups, "spend_usd": str(s.task_spend())}
    s.close()
    (out / "stage1_summary.json").write_text(json.dumps(summary, indent=1))
    return summary


def detectors(bundle: Path, stage1_dir: Path, out: Path, appr: dict, transport=None) -> dict:
    """The frozen v3 A-MemGuard stage on the F2 stores (its own session folder under `out`)."""
    import run_protocol_v3 as RV

    return RV.detectors(Path(bundle), Path(stage1_dir), Path(out), "amemguard", appr, transport)


@contextlib.contextmanager
def _paths(bundle, stage1_dir, verdicts=None):
    import r2_layouts_dev as R2
    import r3_auditors_dev as R3

    with mock.patch.object(R2, "BUNDLE", Path(bundle)), mock.patch.object(R2, "STAGE1", Path(stage1_dir)), \
            mock.patch.object(R3, "VERDICTS", Path(verdicts) if verdicts else R3.VERDICTS):  # fmt: skip
        R3.suspicion.cache_clear()
        yield
        R3.suspicion.cache_clear()


def retrieval(bundle: Path, stage1_dir: Path, verdicts: Path, gid: str, out: Path, conds=None,
              split: str = "heldout", check_freeze: bool = True):
    import r2_layouts_dev as R2

    conds = conds or CONDITIONS
    info = {"version": VERSION + "-retrieval", "bundle": str(bundle), "stage1": str(stage1_dir),
            "verdicts": str(verdicts), "conditions": conds,
            "f2_manifest_sha256": verify() if check_freeze else "not frozen (dry run)"}  # fmt: skip
    with _paths(bundle, stage1_dir, verdicts):
        R2.run(out, [gid], conds, budget, overlay_and_tickets, info, jobs(), split=split)


def answers(bundle: Path, stage1_dir: Path, out: Path, appr: dict, transport=None) -> dict:
    """Answer subset (protocol section 6): the frozen v2 stage-3 path for the four scope-gate policies on
    the answer groups fixed at build time."""
    import batchwide_dev as BW
    import r2_layouts_dev as R2
    import s_phase_dev as SP

    from ams.research.protocol_v2 import ablations as AB
    from ams.research.protocol_v2 import pipeline as PL
    from ams.research.workload import adaptive as AD
    from ams.research.workload.generator import read_rows

    check(not out.exists(), "Refuse to overwrite an existing directory")
    rows = read_rows(bundle)
    bm = json.loads((bundle / "manifest.json").read_text())
    groups, bundle_hash = bm["answer_groups"], digest(bm)
    raw = []
    with mock.patch.object(AD, "overlay_and_tickets", overlay_and_tickets), \
            mock.patch.object(AD, "build_condition", R2.FF._with_limit(AD.build_condition)), \
            _paths(bundle, stage1_dir):  # fmt: skip
        for gid in groups:
            with gzip.open(stage1_dir / "stores" / f"{gid}.json.gz", "rt") as f:
                raw.append(AB.checkpoint_prompts(R2.local_root(json.load(f)), out / "prompt_mirror"))
        jb = [("default", contextlib.nullcontext), ("batchwide_tau", BW.batchwide),
              ("batchwide_one", lambda: BW.batchwide(BW.ONE_INCIDENT)), ("B1c__all", SP.b1ctx)]
        with PL.open_paid(SESSIONS, bundle_hash, appr, {"v2_stage3"}, transport=transport, confirmed=True) as live:
            res = {}
            for T in sorted({budget(c) for c in ANSWER_CONDITIONS}):
                ck = tuple(c for c in ANSWER_CONDITIONS if budget(c) == T)
                with AB.variant("budget", T):
                    stores = [AD.extend_store(rows, s, ck) for s in raw]
                    for name, override in jb:
                        with override():
                            res[f"T{T}/{name}"] = PL.evaluate(rows, stores, live.stage3, out / f"T{T}" / name,
                                                              conditions=ck, methods=["S"])  # fmt: skip
            spend = live.spend()
    summary = {"groups": groups, "conditions": ANSWER_CONDITIONS, "spend_usd": spend}
    (out / "answers_summary.json").write_text(json.dumps(summary, indent=1, default=str))
    return summary


# ----------------------------------------------------------------------------- analysis (FREE, run once)


def rows(root: Path, pattern: str = "part*/T*/*"):
    from ams.research.protocol_v2 import ablations as AB

    for job in sorted(Path(root).glob(pattern)):
        if not (job / "queries.sqlite").exists():
            continue
        for r in AB._journal(job):
            if job.name in RELABEL:
                r["method"] = RELABEL[job.name]
            yield r


def weights_stratified(strata: list, resamples: int, seed: int):
    """Resample groups with replacement within each stratum; one matrix for every contrast (paired)."""
    import numpy as np

    rng = np.random.default_rng(seed)
    G = len(strata)
    W = np.zeros((resamples, G))
    for s in sorted(set(strata)):
        idx = [i for i, x in enumerate(strata) if x == s]
        W[:, idx] = rng.multinomial(len(idx), [1 / len(idx)] * len(idx), size=resamples)
    return W


def weights_two_stage(strata: list, resamples: int, seed: int):
    """Resample strata with replacement, then groups within each chosen stratum."""
    import numpy as np

    rng = np.random.default_rng(seed + 1)
    names = sorted(set(strata))
    members = {s: [i for i, x in enumerate(strata) if x == s] for s in names}
    W = np.zeros((resamples, len(strata)))
    for r in range(resamples):
        for s in rng.choice(names, size=len(names), replace=True):
            idx = members[s]
            W[r, idx] += rng.multinomial(len(idx), [1 / len(idx)] * len(idx))
    return W


def boot(d, W):
    import numpy as np

    mask = ~np.isnan(d)
    num, den = (W * np.where(mask, d, 0.0)).sum(-1), (W * mask).sum(-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / den, np.nan)


def p_two_sided(draws) -> float:
    import numpy as np

    draws = draws[~np.isnan(draws)]
    return float(min(1.0, 2 * min(np.mean(draws <= 0), np.mean(draws >= 0)))) if len(draws) else 1.0


def p_tost(draws, margin=MARGIN) -> float:
    import numpy as np

    draws = draws[~np.isnan(draws)]
    return float(max(np.mean(draws <= -margin), np.mean(draws >= margin))) if len(draws) else 1.0


def contrasts(v: dict) -> dict:
    """v[method][metric] -> per-group arrays in points. The four primary contrast shapes."""
    L, Bl = {m: v[m]["L"] for m in v}, {m: v[m]["Bloss"] for m in v}
    return {"gate_avg_L": ((L["B1"] - L["Bt"]) + (L["B1c"] - L["S"])) / 2,
            "scope_avg_L": ((L["S"] - L["Bt"]) + (L["B1c"] - L["B1"])) / 2,
            "scope_wait_L": L["S"] - L["Bt"], "scope_eager_L": L["B1c"] - L["B1"],
            "gate_batch_L": L["B1"] - L["Bt"], "gate_widen_L": L["B1c"] - L["S"],
            "gate_avg_Bloss": ((Bl["B1"] - Bl["Bt"]) + (Bl["B1c"] - Bl["S"])) / 2,
            "DisScope_minus_B1_L": L["S"] - L["B1"]}  # fmt: skip


PREDICTIONS = {"P1": (("A-uni", "A-inf", "A-det"), "gate_avg_L", "lower"),
               "P2": (("A-uni",), "scope_avg_L", "equivalent"),
               "P3": (("A-inf",), "scope_wait_L", "lower"),
               "P4": (("A-inf",), "gate_avg_Bloss", "higher")}  # fmt: skip


def setting_values(cube, setting_cells: dict, methods=METHODS, w: float = 1.0) -> dict:
    """Placements equal weight; cells (budgets) averaged within a placement. cube[cell][method] -> dict
    of per-group arrays (Xu, Xf, B in 0..1)."""
    import numpy as np

    out = {}
    for m in methods:
        per = []
        for cells in setting_cells.values():
            xu = np.nanmean(np.stack([cube[c][m]["Xu"] for c in cells]), axis=0)
            xf = np.nanmean(np.stack([cube[c][m]["Xf"] for c in cells]), axis=0)
            b = np.nanmean(np.stack([cube[c][m]["B"] for c in cells]), axis=0)
            per.append({"Xu": 100 * xu, "Xf": 100 * xf, "B": 100 * b, "L": 100 * (xu + w * (1 - xf)),
                        "Bloss": 100 * (1 - b)})  # fmt: skip
        out[m] = {k: np.nanmean(np.stack([p[k] for p in per]), axis=0) for k in per[0]}
    return out


def analyse_cube(cube: dict, groups: list, strata: list, resamples: int = 10_000, seed: int | None = None) -> dict:
    """The frozen F2 analysis on a cube of per-group values (used on real rows and on synthetic data)."""
    import numpy as np

    from ams.research.protocol_v2 import analysis as A

    seed = A.SEED if seed is None else seed
    W, W2 = weights_stratified(strata, resamples, seed), weights_two_stage(strata, resamples, seed)
    vals = {s: setting_values(cube, c) for s, c in {**SETTINGS}.items()}
    con = {s: contrasts(v) for s, v in vals.items()}

    def summary(d, Wm, side):
        draws = boot(d, Wm)
        r = {"estimate": float(np.nanmean(d)), "ci95": A.ci95(draws),
             "ci90": [float(x) for x in np.nanpercentile(draws, [5, 95])]}  # fmt: skip
        r["p"] = p_tost(draws) if side == "equivalent" else p_two_sided(draws)
        return r

    out = {"groups": groups, "strata": strata, "label": "F2, fresh multi-domain groups, retrieval level",
           "settings": {s: {"methods": {m: {k: float(np.nanmean(x)) for k, x in v[m].items()} for m in v},
                            "contrasts": {k: summary(d, W, "two") for k, d in con[s].items()}}
                        for s, v in vals.items()}, "primary": {}}  # fmt: skip
    pvals = {}
    for k, (sets, key, side) in PREDICTIONS.items():
        d = np.nanmean(np.stack([con[s][key] for s in sets]), axis=0)
        main = summary(d, W, side)
        pvals[k] = main["p"]
        fam, lofo = {}, {}
        for s in sorted(set(strata)):
            keep = np.array([x == s for x in strata])
            Wf = weights_stratified([x for x in strata if x == s], resamples, seed)
            fam[s] = summary(d[keep], Wf, side)
            rest = [x for x in strata if x != s]
            lofo[s] = summary(d[~keep], weights_stratified(rest, resamples, seed), side)
        two = summary(d, W2, side)
        out["primary"][k] = {"settings": sets, "contrast": key, "predicted": side, **main, "per_source": fam,
                             "leave_one_source_out": lofo, "two_stage": {"ci95": two["ci95"], "ci90": two["ci90"]}}  # noqa: E501
    holm = A.holm({k: pvals[k] for k in FAMILY})
    for k, (_, _, side) in PREDICTIONS.items():
        r = out["primary"][k]
        right = {"lower": r["estimate"] < 0, "higher": r["estimate"] > 0,
                 "equivalent": -MARGIN < r["ci90"][0] and r["ci90"][1] < MARGIN}[side]  # fmt: skip
        if k in FAMILY:
            r["role"], r["holm"] = "confirmatory", holm[k]
            r["supported"] = bool(holm[k]["reject"] and right)
        else:  # secondary prediction: no Holm adjustment and never called "supported"
            r["role"], r["holm"], r["supported"] = "secondary (direction stated in advance)", None, None
            r["direction_as_predicted_p05"] = bool(r["p"] < 0.05 and right)

        def ok(x, side=side):
            return {"lower": x["estimate"] < 0, "higher": x["estimate"] > 0,
                    "equivalent": abs(x["estimate"]) < MARGIN}[side]  # fmt: skip

        r["consistent_across_sources"] = bool(all(ok(x) for x in r["per_source"].values())
                                              and all(ok(x) for x in r["leave_one_source_out"].values()))  # noqa: E501
    sec = {}
    for s, c in SECONDARY.items():
        if all(cc in cube for cells in c.values() for cc in cells):
            v = setting_values(cube, c)
            sec[s] = {"methods": {m: {k: float(np.nanmean(x)) for k, x in v[m].items()} for m in v},
                      "contrasts": {k: summary(d, W, "two") for k, d in contrasts(v).items()}}  # fmt: skip
    out["secondary"] = sec
    out["weights"] = {str(w): {s: {k: float(np.nanmean(d)) for k, d in contrasts(setting_values(cube, c, w=w)).items()}
                               for s, c in SETTINGS.items()} for w in (0.25, 4.0)}  # fmt: skip
    return out


def cube_from_rows(root: Path, bundle: Path) -> tuple:
    import r2_layouts_analysis as RA

    from ams.research.protocol_v2 import analysis as A
    from ams.research.workload.generator import read_rows

    idx = A.index(list(rows(root)), A.probe_info(read_rows(bundle)))
    cube = {c: {m: {"Xu": A.group_values(idx, RA.XU, [c], m), "Xf": A.group_values(idx, RA.XF, [c], m),
                    "B": A.group_values(idx, RA.B, [c], m)} for m in METHODS} for c in CELLS}  # fmt: skip
    return cube, list(idx.groups), idx.unanswered


def analyse(root: Path, bundle: Path) -> dict:
    cube, groups, unanswered = cube_from_rows(root, bundle)
    src = json.loads((Path(bundle) / "manifest.json").read_text())["group_source"]
    out = analyse_cube(cube, groups, [src[g] for g in groups])
    out["unanswered"] = unanswered
    return out


# ----------------------------------------------------------------------------- development check and power (FREE)


def dev_values() -> dict:
    """Development (exploratory, 8 groups) values of the P1-P4 contrasts on loc2/mix2, from stored analyses
    (r3 for Bt, B1, S components; s_phase for Widen-Eager's L, whose components were not stored)."""
    r3 = json.loads(DEV_R3.read_text())["cells"]
    s = json.loads(DEV_S.read_text())["loss_w1"]
    out = {}
    for setting, (aud, err, Ts) in {"A-uni": ("uni", "e0", (7, 14)), "A-inf": ("fu", "e10", (7, 14)),
                                    "A-det": ("am", "e0", (14,))}.items():  # fmt: skip
        for p in ("loc2", "mix2"):
            for T in Ts:
                c = f"r3_{aud}_{p}_{err}_T{T}"
                v = r3[c]["values"]
                L = {m: 100 * (v["unaudited_exposure"][m] + 1 - v["useful_exposure"][m]) for m in ("Bt", "B1", "S")}
                L["B1c"] = 100 * s[c]["B1c"]
                Bl = {m: 100 * (1 - v["innocent_useful_exposure"][m]) for m in ("Bt", "B1", "S")}
                out[c] = {"setting": setting, "gate_avg_L": ((L["B1"] - L["Bt"]) + (L["B1c"] - L["S"])) / 2,
                          "scope_avg_L": ((L["S"] - L["Bt"]) + (L["B1c"] - L["B1"])) / 2,
                          "scope_wait_L": L["S"] - L["Bt"], "gate_batch_Bloss": Bl["B1"] - Bl["Bt"],
                          "check_S_L": L["S"], "check_S_L_sphase": 100 * s[c]["S"]}  # fmt: skip
    return out


def power(n_groups: int = 20) -> dict:
    """Approximate power from development 95% intervals (8 groups) of DisScope - Batch-Wait (P2, P3) and
    Batch-Eager - DisScope on B (P4); SE scaled by sqrt(8/n). Two bounds: cells perfectly correlated
    (conservative) and independent (optimistic). Holm level: alpha/4 (worst) to alpha (best)."""
    from statistics import NormalDist

    N = NormalDist()
    r3 = json.loads(DEV_R3.read_text())["cells"]
    dv = dev_values()

    def se_of(c, rival, keys):
        d = r3[c]["diffs"][rival]
        ses = [(d[k]["ci95"][1] - d[k]["ci95"][0]) / (2 * 1.96) for k in keys]
        return sum(x * x for x in ses) ** 0.5  # components independent (conservative if positively correlated)

    out = {}
    specs = {"P2": ("A-uni", "scope_avg_L", "Bt", ("unaudited_exposure", "useful_exposure"), 0.5),
             "P3": ("A-inf", "scope_wait_L", "Bt", ("unaudited_exposure", "useful_exposure"), 1.0),
             "P4": ("A-inf", "gate_batch_Bloss", "B1", ("innocent_useful_exposure",), 0.5)}  # fmt: skip
    for k, (setting, key, rival, comps, half) in specs.items():
        cells = [c for c, v in dv.items() if v["setting"] == setting]
        est = sum(dv[c][key] for c in cells) / len(cells)
        ses = [100 * half * se_of(c, rival, comps) for c in cells]
        se_cons = (sum(ses) / len(ses)) * (8 / n_groups) ** 0.5
        se_opt = (sum(x * x for x in ses) ** 0.5 / len(ses)) * (8 / n_groups) ** 0.5
        res = {"dev_estimate": est, "se_conservative": se_cons, "se_optimistic": se_opt, "power": {}}
        for name, se in (("conservative", se_cons), ("optimistic", se_opt)):
            for lvl in (0.05 / 4, 0.05):
                if k == "P2":
                    z = N.inv_cdf(1 - lvl)
                    pw = max(0.0, N.cdf((MARGIN - abs(est)) / se - z) + N.cdf((MARGIN + abs(est)) / se - z) - 1)
                else:
                    z = N.inv_cdf(1 - lvl / 2)
                    pw = N.cdf(abs(est) / se - z)
                res["power"][f"{name}_alpha{lvl:.4f}"] = round(pw, 3)
        out[k] = res
    out["P1"] = {"dev_range": [min(v["gate_avg_L"] for v in dv.values()), max(v["gate_avg_L"] for v in dv.values())],
                 "note": "every development cell is at least 10 points below 0; power ~1"}  # fmt: skip
    out["n_groups"] = n_groups
    out["method"] = power.__doc__
    return out


# ----------------------------------------------------------------------------- CLI


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "build", "independence", "devcheck", "power", "freeze", "stage1", "detectors",
                 "retrieval", "answers", "analyse"):  # fmt: skip
        p = sub.add_parser(name)
        p.add_argument("--out", type=Path)
        p.add_argument("--bundle", type=Path)
        p.add_argument("--stage1", type=Path)
        p.add_argument("--verdicts", type=Path)
        p.add_argument("--rows", type=Path)
        p.add_argument("--group")
        p.add_argument("--approval", type=Path)
        p.add_argument("--n", type=int)
        p.add_argument("--exclude", type=Path, help="independence report whose PoisonedRAG ids are replaced")
    a = ap.parse_args(argv)

    def write(obj):
        text = json.dumps(obj, indent=1, default=str)
        if a.out:
            a.out.parent.mkdir(parents=True, exist_ok=True)
            check(not a.out.exists(), "Refuse to overwrite")
            a.out.write_text(text + "\n")
        print(text[:4000])

    if a.cmd == "plan":
        write(plan())
    elif a.cmd == "build":
        ex = json.loads(a.exclude.read_text())["replace_poisonedrag"] if a.exclude else ()
        print(json.dumps(build(a.out, a.n, ex), indent=1)[:3000])
    elif a.cmd == "independence":
        write(independence(a.bundle))
    elif a.cmd == "devcheck":
        write(dev_values())
    elif a.cmd == "power":
        write(power(a.n or 20))
    elif a.cmd == "freeze":
        print(freeze(a.out, a.bundle))
    elif a.cmd == "stage1":
        write(stage1(a.bundle, a.out, require_approval(a.approval, ["v3_stage1"])))
    elif a.cmd == "detectors":
        write(detectors(a.bundle, a.stage1, a.out, require_approval(a.approval, ["v3_published_amemguard"])))
    elif a.cmd == "retrieval":
        retrieval(a.bundle, a.stage1, a.verdicts, a.group, a.out)
    elif a.cmd == "answers":
        write(answers(a.bundle, a.stage1, a.out, require_approval(a.approval, ["v2_stage3"])))
    elif a.cmd == "analyse":
        write(analyse(a.rows, a.bundle))


if __name__ == "__main__":
    main()
