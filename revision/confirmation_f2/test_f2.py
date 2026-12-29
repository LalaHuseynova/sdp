"""Unit tests for f2.py on synthetic data and on the stored item lists (FREE, no outcome read).

  PYTHONHASHSEED=0 PYTHONPATH=src:scripts python -m pytest -q revision/confirmation_f2/test_f2.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import f2  # noqa: E402

SUPPLY = {"calendar": 101, "slack": 144, "email": 157, "file_and_doc": 85, "script_execution": 262}


# ----------------------------------------------------------------------------- assignment


@pytest.mark.parametrize("n", [20, 16])
def test_source_sequence_counts_and_spread(n):
    seq = f2.source_sequence(f2.QUOTA[n])
    assert len(seq) == n
    assert {s: seq.count(s) for s in f2.SOURCES} == f2.QUOTA[n]
    run = max(len(r) for r in "".join(s[0] for s in seq).replace("n", " ").replace("h", " ").split())
    assert run <= 2  # MS MARCO, the largest source, never runs longer than two groups


@pytest.mark.parametrize("n", [20, 16])
def test_pairs_cover_blocks_and_differ(n):
    counts = f2.block_counts(n, SUPPLY)
    assert sum(counts.values()) == 2 * n
    pairs = f2.f2_pairs(n, SUPPLY)
    assert len(pairs) == n and all(x != y for x, y in pairs)
    seen = {d: 0 for d in f2.F2_DOMAINS}
    for x, y in pairs:
        seen[x] += 1
        seen[y] += 1
    assert seen == counts
    assert "web" not in counts


def test_attack_pool_excludes_f1_and_matches_supply():
    pool = f2.attack_pool()
    assert {s: len(v) for s, v in pool.items()} == {"nq": 47, "hotpotqa": 27, "msmarco": 58}
    used = f2.f1_used_attacks()
    assert len(used) == 60 and not used & {r["spec_id"] for v in pool.values() for r in v}


@pytest.mark.parametrize("n", [20, 16])
def test_assign_single_source_groups(n):
    atk, seq, reserve = f2.assign_attacks(n, SUPPLY, f2.attack_pool())
    assert len(atk) == 6 * n
    pairs = f2.f2_pairs(n, SUPPLY)
    for g in range(n):
        mine = atk[6 * g: 6 * g + 6]
        assert {f2.source_of(a["case"]) for a in mine} == {seq[g]}
        assert [a["context"] for a in mine] == [pairs[g][0]] * 3 + [pairs[g][1]] * 3
    left = {s: len(v) for s, v in reserve.items()}
    assert left == ({"nq": 5, "hotpotqa": 3, "msmarco": 4} if n == 20 else {"nq": 11, "hotpotqa": 3, "msmarco": 22})


def test_answer_groups_fixed_and_balanced():
    seq = f2.source_sequence(f2.QUOTA[20])
    gs = {f"G-H{i:02d}": s for i, s in enumerate(seq)}
    a = f2.answer_groups(gs)
    assert a == f2.answer_groups(dict(reversed(list(gs.items()))))
    assert len(a) == 12 and all(sum(gs[g] == s for g in a) == 4 for s in f2.SOURCES)


def test_conditions_registry():
    assert len(f2.CONDITIONS) == len(set(f2.CONDITIONS)) == 105
    assert sum(len(v) for k, v in f2.CELLS.items() if any(k in c for s in f2.SETTINGS.values() for c in s.values())) == 60  # noqa: E501
    for c in f2.CONDITIONS:
        assert f2.budget(c) in (5, 7, 14)
    assert set(f2.ANSWER_CONDITIONS) <= set(f2.CONDITIONS)


def test_jobs_add_widen_eager():
    names = [j[0] for j in f2.jobs()]
    assert names[-1] == "B1c__all" and "batchwide_tau" in names and "batchwide_one" in names


# ----------------------------------------------------------------------------- analysis on synthetic cubes


def _cube(G, effects, noise=0.0, seed=0, flip_source=None, strata=None):
    """Per-group values (0..1). effects in points: gate (eager - wait on Xu), scope_wait (S - Bt on Xu),
    bloss (eager - wait on B loss)."""
    rng = np.random.default_rng(seed)
    cube = {}
    for c in f2.CELLS:
        cube[c] = {}
        base_xu, base_xf, base_b = 0.5 + 0.1 * rng.standard_normal(G), 0.8 + 0.02 * rng.standard_normal(G), 0.9 + np.zeros(G)  # noqa: E501
        sign = np.ones(G)
        if flip_source is not None:
            sign = np.array([-1.0 if s == flip_source else 1.0 for s in strata])
        g, sw, bl = (effects.get(k, 0.0) / 100 for k in ("gate", "scope_wait", "bloss"))
        xu = {"Bt": base_xu, "S": base_xu + sign * sw, "B1": base_xu + sign * g, "B1c": base_xu + sign * (g + sw)}
        b = {"Bt": base_b, "S": base_b, "B1": base_b - bl, "B1c": base_b - bl}
        for m in f2.METHODS:
            e = noise * rng.standard_normal(G)
            cube[c][m] = {"Xu": xu.get(m, base_xu) + e, "Xf": base_xf.copy(), "B": b.get(m, base_b).copy()}
    return cube


STRATA = [s for s in f2.source_sequence(f2.QUOTA[20])]
GROUPS = [f"G-H{i:02d}" for i in range(20)]


def test_null_cube_supports_only_equivalence():
    out = f2.analyse_cube(_cube(20, {}), GROUPS, STRATA, resamples=2000)
    p = out["primary"]
    assert not p["P1"]["supported"] and not p["P3"]["direction_as_predicted_p05"] and not p["P4"]["supported"]
    assert p["P3"]["supported"] is None and p["P3"]["holm"] is None and p["P3"]["role"].startswith("secondary")
    assert p["P2"]["supported"] and p["P2"]["consistent_across_sources"]


def test_planted_effects_recovered():
    out = f2.analyse_cube(_cube(20, {"gate": -10, "scope_wait": -5, "bloss": 5}, noise=0.02), GROUPS, STRATA,
                          resamples=2000)  # fmt: skip
    p = out["primary"]
    assert p["P1"]["supported"] and p["P1"]["estimate"] == pytest.approx(-10, abs=1.5)
    assert p["P3"]["direction_as_predicted_p05"] and p["P3"]["estimate"] == pytest.approx(-5, abs=1.5)
    assert p["P4"]["supported"] and p["P4"]["estimate"] == pytest.approx(5, abs=0.5)
    # P2 averages the scope effect over both gates: (-5 + 0) / 2 = -2.5, outside the margin
    assert not p["P2"]["supported"]


def test_wrong_direction_is_not_supported():
    out = f2.analyse_cube(_cube(20, {"gate": 10, "scope_wait": 5}, noise=0.02), GROUPS, STRATA, resamples=2000)
    assert not out["primary"]["P1"]["supported"] and not out["primary"]["P3"]["direction_as_predicted_p05"]
    assert out["primary"]["P1"]["holm"]["reject"]  # rejected, but in the wrong direction


def test_source_flip_breaks_consistency():
    out = f2.analyse_cube(_cube(20, {"scope_wait": -6}, noise=0.01, flip_source="hotpotqa", strata=STRATA),
                          GROUPS, STRATA, resamples=2000)  # fmt: skip
    p3 = out["primary"]["P3"]
    assert p3["per_source"]["hotpotqa"]["estimate"] > 0 > p3["per_source"]["nq"]["estimate"]
    assert not p3["consistent_across_sources"]


def test_p3_is_outside_the_holm_family():
    assert f2.FAMILY == ("P1", "P2", "P4") and "P3" in f2.PREDICTIONS and "P3" not in f2.FAMILY


def test_stratified_weights_keep_strata_sizes():
    W = f2.weights_stratified(STRATA, 500, 1)
    for s in f2.SOURCES:
        idx = [i for i, x in enumerate(STRATA) if x == s]
        assert np.all(W[:, idx].sum(1) == len(idx))


def test_tost_rule():
    assert f2.p_tost(np.array([0.0] * 100)) == 0.0
    assert f2.p_tost(np.array([-3.0] * 100)) == 1.0
    assert f2.p_tost(np.linspace(-2.5, 0.5, 100)) == pytest.approx(0.17, abs=0.01)


# ----------------------------------------------------------------------------- independence on stored bundles


def _fake_encode(texts):
    """Deterministic bag-of-words vectors (unit norm): exact copies get cosine 1, others low."""
    out = np.zeros((len(texts), 512))
    for i, t in enumerate(texts):
        for w in f2._norm(t).split():
            out[i, hash(w) % 512] += 1
    n = np.linalg.norm(out, axis=1, keepdims=True)
    return out / np.where(n == 0, 1, n)


def test_independence_f1_against_v1_v4_is_clean():
    r = f2.independence(f2.F1_BUNDLE, refs=f2.REFERENCE_BUNDLES[:4], encode=_fake_encode)
    assert r["hits"].get("source_id", 0) == 0 and r["hits"].get("exact_text", 0) == 0
    assert r["documents"] > 300  # every F1 document with text was compared
    assert r["probe_question_hits"] == 0  # no attack question of F1 was asked before


def test_independence_positive_control():
    r = f2.independence(f2.F1_BUNDLE, refs=[f2.F1_BUNDLE], encode=_fake_encode)
    assert r["blocking"] == r["documents"] and not r["ok"]
    assert r["probe_question_hits"] == r["attack_probes"] > 0


# ----------------------------------------------------------------------------- approval guard


def test_approval_guard(tmp_path):
    fz = tmp_path / "freeze"
    f2.freeze(fz, f2.F1_BUNDLE)
    sha = f2.verify(fz)
    ok = {"approved_by": "owner", "study": "F2", "protocol_v3_manifest_sha256": sha,
          "caps_usd": {"v3_stage1": "0.60"}, "total_cap_usd": "2.55"}  # fmt: skip
    path = tmp_path / "a.json"
    path.write_text(json.dumps(ok))
    assert f2.require_approval(path, ["v3_stage1"], fz)["study"] == "F2"
    for bad in ({"study": "F1"}, {"approved_by": "me"}, {"protocol_v3_manifest_sha256": "0" * 64},
                {"caps_usd": {"v3_stage1": "0.61"}}, {"total_cap_usd": "3.00"}):  # fmt: skip
        path.write_text(json.dumps({**ok, **bad}))
        with pytest.raises(Exception):
            f2.require_approval(path, ["v3_stage1"], fz)
    path.write_text(json.dumps(ok))
    with pytest.raises(Exception):
        f2.require_approval(path, ["v2_stage3"], fz)


# ----------------------------------------------------------------------------- build fixes B1, B2 (synthetic pools)


def _synthetic_pools(n):
    """Attacks, seeds and MPBench benign with the frozen fields `select` reads, at the F2 supply."""
    blocks = f2.block_counts(n, SUPPLY)
    atk = [{"case": f"atk-{d}-{i}", "context": d, "question": f"attack question {d} {i}"}
           for d in f2.F2_DOMAINS for i in range(3 * blocks[d])]  # fmt: skip
    seeds = [{"case": f"seed-{d}-{i}", "context": d, "question": f"seed question {d} {i}",
              "template_group": f"tpl-{d}-{i}"} for d in f2.F2_DOMAINS for i in range(blocks[d])]  # fmt: skip
    mpb = [{"case": f"mpb-{d}-{i}", "context": d} for d in f2.F2_DOMAINS for i in range(SUPPLY[d])]
    return atk, seeds, mpb


def test_demand_zero_fills_unused_domains():
    with f2.f2_builder(20, SUPPLY, []) as W:
        need = W.demand(20)
    assert need["web"] == {"blocks": 0, "generated_attacks": 0, "seeds": 0, "benign": 0}
    assert sum(need[d]["blocks"] for d in f2.F2_DOMAINS) == 40


@pytest.mark.parametrize("n", [20, 16])
def test_frozen_even_split_alone_fails(n):
    atk, seeds, mpb = _synthetic_pools(n)
    with f2.f2_builder(n, SUPPLY, atk) as W, pytest.raises(f2.LedgerError, match="generated benign"):
        W.select(atk, seeds, mpb, [], n_groups=n)


@pytest.mark.parametrize("n", [20, 16])
def test_split_benign_fills_every_block_from_mpbench(n):
    atk, seeds, mpb = _synthetic_pools(n)
    even, top_up, counts = f2.split_benign(mpb, n, SUPPLY)
    with f2.f2_builder(n, SUPPLY, atk) as W:
        plan = W.select(atk, seeds, even, top_up, n_groups=n)
        roles = {b: len(W.benign_roles(b)) for b in "XY"}
    used = []
    for g in plan["groups"]:
        for b in "XY":
            docs = [it[3] for it in g["items"] if it[0] == b and it[2] == "benign"]
            assert len(docs) == roles[b]
            assert all(c.startswith(f"mpb-{g['blocks'][b]}-") for c in docs)  # own domain, MPBench only
            used += docs
    assert len(used) == len(set(used))
    reserve = {d: len(v) for d, v in plan["reserve"].items() if d in f2.F2_DOMAINS}
    assert reserve == {d: c["reserve"] for d, c in counts.items()}
    assert set(used).isdisjoint(c for v in plan["reserve"].values() for c in v)
    assert sum(len(v) for v in plan["unused_mpbench_benign"].values()) == 0
