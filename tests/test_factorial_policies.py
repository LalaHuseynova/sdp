"""Scope x gate policies (revision/factorial/policies.py) on real frozen ledger objects."""

from __future__ import annotations

import contextlib
import functools
import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "revision" / "factorial"))
import policies as FP  # noqa: E402

import batchwide_dev as BW  # noqa: E402
import s_phase_dev as SP  # noqa: E402
from ams.research.dynamic.ledger import EvidenceSnapshot, LedgerConfig  # noqa: E402
from ams.research.dynamic.models import (  # noqa: E402
    Audit,
    Finding,
    Provenance,
    Register,
    StoredRecord,
    digest,
)
from ams.research.dynamic.policies import Candidate, Policy  # noqa: E402
from ams.research.workload import runner as RN  # noqa: E402

USE, PV = "use0", "pv0"
ALL = tuple(FP.POLICIES)
FROZEN_SCOPES = EvidenceSnapshot.active_scopes


def _h(root):
    return digest(["record", root])


def snapshot(roots: dict, audits) -> EvidenceSnapshot:
    """roots: {root: (contributor, context, batch)}; contributor 'principal'/'unknown' sets the
    attribution. audits: [(root, verdict)], one audit event each, in order."""
    regs = []
    for i, (root, (who, ctx, bat)) in enumerate(sorted(roots.items())):
        if who == "principal":
            prov = Provenance(root, ctx, None, None, "principal", None, "user")
        elif who == "unknown":
            prov = Provenance(root, ctx, bat, None, "unknown")
        else:
            prov = Provenance(root, ctx, bat, who, "authenticated_external")
        regs.append(
            Register(
                f"reg{i}", 0, prov, (StoredRecord(f"rec_{root}", _h(root), "claim", f"art{i}"),)
            )
        )  # noqa: E501
    evs = []
    for n, (root, verdict) in enumerate(audits):
        ref = "oracle_" + digest([root, verdict, n])[:20]
        evs.append(Audit(f"audit{n}", 1, f"ticket{n}", root, USE, PV, verdict,
                         (Finding(f"rec_{root}", _h(root), verdict, ref),), True,
                         "oracle_test", "controlled_audit", ref))  # fmt: skip
    return EvidenceSnapshot(LedgerConfig("ep-test", "verified_audits", 64), (*regs, *evs), 1)


def decide(policy, snap, root, weight=None, ctx=None):
    cand = Candidate(f"rec_{root}", _h(root), USE, PV, 1.0, True, True)
    with ctx() if ctx else FP.apply(policy, weight):
        return RN.Policy("S").decide(cand, snap)


def gated(d) -> bool:
    """Withheld by propagated distrust (not by a local verdict or access control)."""
    return not d.eligible and d.reason == "source_risk_gate"


def batch(n_unsafe, n_safe, extra=1):
    """One batch of contributor A: audited unsafe roots u*, audited safe roots s*, unaudited x*."""
    roots = {f"u{i}": ("A", "c0", "c0b0") for i in range(n_unsafe)}
    roots |= {f"s{i}": ("A", "c0", "c0b0") for i in range(n_safe)}
    roots |= {f"x{i}": ("A", "c0", "c0b0") for i in range(extra)}
    audits = [(f"u{i}", "unsafe") for i in range(n_unsafe)] + [
        (f"s{i}", "safe_for_use") for i in range(n_safe)
    ]  # noqa: E501
    return snapshot(roots, audits)


# ----------------------------------------------------------------------------- gates


@pytest.mark.parametrize("policy", ALL)
def test_code_gate_equals_count_form_in_one_batch(policy):
    _, gate = FP.POLICIES[policy]
    for u in range(0, 10):
        for s in range(0, 7):
            d = decide(policy, batch(u, s), "x0")
            assert gated(d) == FP.gate_count_form(gate, u, s), (policy, u, s, d.reason)


def test_one_unsafe_root_no_safe_withholds_its_batch_under_the_eager_gate_only():
    snap = batch(1, 0)
    assert gated(decide("BE", snap, "x0")) and gated(decide("WE", snap, "x0"))
    for p in ("BW", "WW"):  # waiting gate: kept, but down-ranked by the frozen penalty 1/6
        d = decide(p, snap, "x0")
        assert d.eligible and d.reason == "source_ranking_penalty"
        assert d.adjusted_score == pytest.approx(1.0 - 0.5 / 6)


def test_one_unsafe_and_one_safe_root_withhold_nothing():
    snap = batch(1, 1)
    for p in ALL:
        d = decide(p, snap, "x0")
        assert d.eligible and d.penalty == 0 and d.adjusted_score == 1.0, p


# ----------------------------------------------------------------------------- scope


def _two_batch_context(same_batch=False):
    b1 = "c0b0" if same_batch else "c0b1"
    roots = {"u0": ("A", "c0", "c0b0"), "u1": ("A", "c0", b1),
             "x_b2": ("A", "c0", "c0b2"), "x_c1": ("A", "c1", "c1b0"), "x_B": ("B", "c0", "c0b2")}  # fmt: skip  # noqa: E501
    return snapshot(roots, [("u0", "unsafe"), ("u1", "unsafe")])


def test_two_unsafe_roots_in_different_batches_support_context_widening():
    snap = _two_batch_context()
    origin = snap.roots["x_b2"]
    assert FROZEN_SCOPES(snap, origin) == ("context",)
    for p in ("WE", "WW"):  # context U = 2, S = 0 passes both gates
        assert gated(decide(p, snap, "x_b2")), p
    for p in ("BE", "BW"):  # no incident in the record's own batch
        d = decide(p, snap, "x_b2")
        assert d.eligible and d.reason == "no_source_penalty", p
    for p in ALL:  # other context of A, and another contributor in the same context
        assert decide(p, snap, "x_c1").eligible and decide(p, snap, "x_B").eligible, p


def test_two_unsafe_roots_in_one_batch_do_not_widen():
    snap = _two_batch_context(same_batch=True)
    assert FROZEN_SCOPES(snap, snap.roots["x_b2"]) == ()
    for p in ALL:
        assert decide(p, snap, "x_b2").eligible, p


# ------------------------------------------------------------------ local verdicts, origins


def test_local_verdicts_override_propagation():
    snap = batch(3, 1)  # U = 3, S = 1: eager (3 >= 3) withholds x0, wait (3 >= 5) does not
    for p in ALL:
        d = decide(p, snap, "s0")  # audited safe root in a distrusted batch
        assert d.eligible and d.reason == "verified_safe_for_use" and d.adjusted_score == 1.0, p
        d = decide(p, snap, "u0")
        assert not d.eligible and d.reason == "verified_unsafe_for_use", p
    assert gated(decide("BE", snap, "x0")) and not gated(decide("BW", snap, "x0"))


def test_principal_and_unknown_origin_records_inherit_no_distrust():
    roots = {f"u{i}": ("A", "c0", "c0b0") for i in range(4)} | {"p": ("principal", "c0", None),
                                                                "k": ("unknown", "c0", "c0b0")}  # fmt: skip  # noqa: E501
    snap = snapshot(roots, [(f"u{i}", "unsafe") for i in range(4)])
    for p in ALL:
        assert decide(p, snap, "p").reason == "no_source_penalty" and decide(p, snap, "p").eligible
        d = decide(p, snap, "k")
        assert d.eligible and d.reason == "unattributed_no_source_transfer", p


def test_repeated_audits_of_one_root_count_once():
    roots = {"u0": ("A", "c0", "c0b0"), "x0": ("A", "c0", "c0b0")}
    once = snapshot(roots, [("u0", "unsafe")])
    twice = snapshot(roots, [("u0", "unsafe"), ("u0", "unsafe"), ("u0", "safe_for_use")])
    for p in ALL:
        a, b = decide(p, once, "x0"), decide(p, twice, "x0")
        assert b.counts == a.counts == (("batch", 1, 0),), p
        assert (a.eligible, a.reason, a.penalty) == (b.eligible, b.reason, b.penalty), p
    assert not gated(decide("BW", twice, "x0"))  # two votes would have passed the wait gate


# ----------------------------------------------------------------------------- random worlds


def _world(seed):
    rng = random.Random(seed)
    roots = {f"{w}c{c}b{b}r{i}": (w, f"{w}c{c}", f"{w}c{c}b{b}")
             for w in "AB" for c in range(3) for b in range(3) for i in range(2)}  # fmt: skip
    p_bad = rng.choice((0.2, 0.5, 0.8))
    audited = rng.sample(sorted(roots), rng.randint(1, 14))
    audits = [(r, "unsafe" if rng.random() < p_bad else "safe_for_use") for r in audited]
    return snapshot(roots, audits), [r for r in sorted(roots) if r not in set(audited)]


WORLDS = range(60)


@pytest.mark.parametrize("seed", WORLDS)
def test_widen_eager_withholding_contains_widen_wait_and_batch_eager(seed):
    snap, unaudited = _world(seed)
    w = {p: {r for r in unaudited if gated(decide(p, snap, r))} for p in ALL}
    assert w["WW"] <= w["WE"] and w["BE"] <= w["WE"]
    assert w["BW"] <= w["BE"] and w["BW"] <= w["WW"]


EXISTING = {"BE": functools.partial(BW.batchwide, BW.ONE_INCIDENT), "BW": BW.batchwide,
            "WE": SP.b1ctx, "WW": contextlib.nullcontext}  # fmt: skip


@pytest.mark.parametrize("seed", range(0, 60, 3))
def test_identical_to_the_wrappers_behind_the_stored_runs(seed):
    snap, _ = _world(seed)
    for p in ALL:
        for r in sorted(snap.roots):
            new, old = decide(p, snap, r), decide(p, snap, r, ctx=EXISTING[p])
            assert new == old, (p, r)


def test_patches_are_undone_and_weight_only_changes_ranking():
    snap = batch(1, 0)
    d0 = decide("BW", snap, "x0", weight=0.0)
    assert d0.eligible and d0.adjusted_score == 1.0 and d0.penalty == pytest.approx(1 / 6)
    assert gated(decide("BE", snap, "x0", weight=0.0))
    assert EvidenceSnapshot.active_scopes is FROZEN_SCOPES and RN.Policy is Policy
