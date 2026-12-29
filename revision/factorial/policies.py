"""The four policies of the scope x gate factorial, as scoped runtime overrides of the frozen S arm.

Scope:  batch  - only the record's own batch can carry distrust (batchwide_dev.batch_only);
        widen  - DisScope's frozen support rules (EvidenceSnapshot.active_scopes):
                 batch after one unsafe root in it; context after unsafe roots in >= 2 of its
                 batches; contributor after >= 4 unsafe roots in >= 2 such contexts.
Gate:   eager  - withhold when n- >= 2 n+ + 1 (Beta threshold 1/6, batchwide_dev.ONE_INCIDENT);
        wait   - withhold when n- >= 3 n+ + 2 (frozen threshold 1/4).
n- / n+ count distinct audited roots with an unsafe / safe verdict in the scope
(ledger.observations: one vote per root; a root with any unsafe audit counts as unsafe).
A record takes the largest penalty over its active scopes; the gate is applied to it.

Everything else is the frozen code: SAFE-Mem admission, access control, exact local audit
overrides (verified unsafe withheld, verified safe kept), principal and unknown-origin records
(no transfer) and down-ranking below the gate (score - weight * penalty, frozen weight 0.5).
Nothing frozen is edited; every patch is undone on exit. No new parameter: `weight` exists only
for the withholding-only sensitivity check (weight 0 removes down-ranking for all four).

Exact equivalence with the wrappers behind the stored runs (checked in
tests/test_factorial_policies.py):
  Batch-Eager = batchwide_dev.batchwide(ONE_INCIDENT)   stored label B1  (paper: Batch-First)
  Batch-Wait  = batchwide_dev.batchwide()               stored label Bt  (paper: B-tau)
  Widen-Eager = s_phase_dev.b1ctx()                     stored label B1c (earlier: DisScope-1)
  Widen-Wait  = the frozen S arm, no patch              stored label S   (paper: DisScope)
"""

from __future__ import annotations

import contextlib
import functools
import sys
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import batchwide_dev as BW  # noqa: E402
from ams.research.dynamic.ledger import EvidenceSnapshot  # noqa: E402
from ams.research.dynamic.policies import Policy  # noqa: E402
from ams.research.workload import runner as RN  # noqa: E402

POLICIES = {"BE": ("batch", "eager"), "BW": ("batch", "wait"),
            "WE": ("widen", "eager"), "WW": ("widen", "wait")}  # fmt: skip
NAMES = {"BE": "Batch-Eager", "BW": "Batch-Wait", "WE": "Widen-Eager", "WW": "Widen-Wait"}
STORED_LABEL = {"BE": "B1", "BW": "Bt", "WE": "B1c", "WW": "S"}
THRESHOLD = {"eager": BW.ONE_INCIDENT, "wait": 0.25}  # 0.25 = Policy's frozen default


def gate_count_form(gate: str, unsafe: int, safe: int) -> bool:
    """The count form of the gate, as stated in the paper (used only to check the code)."""
    return unsafe >= (2 * safe + 1 if gate == "eager" else 3 * safe + 2)


@contextlib.contextmanager
def apply(policy: str, weight: float | None = None):
    """Run the frozen S arm as `policy` inside this block."""
    scope, gate = POLICIES[policy]
    with contextlib.ExitStack() as st:
        if scope == "batch":
            st.enter_context(mock.patch.object(EvidenceSnapshot, "active_scopes", BW.batch_only))
        kw = {}
        if gate == "eager":
            kw["threshold"] = THRESHOLD["eager"]
        if weight is not None:
            kw["weight"] = weight
        if kw:
            st.enter_context(mock.patch.object(RN, "Policy", functools.partial(Policy, **kw)))
        yield
