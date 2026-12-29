"""Runs the real SAFE-Mem policy on tiny ledgers: checks the sentences corrected in Section 3 (free, no model call)."""
from ams.research.dynamic.ledger import EvidenceSnapshot, LedgerConfig
from ams.research.dynamic.models import Provenance, StoredRecord, Register, Audit, Finding
from ams.research.dynamic.policies import Policy, Candidate
import inspect
H = lambda i: f"{i:064x}"
def run(audits, target, use="q_other", n=3):
    """roots (ctx,batch,i); audits {(c,b,i): 'unsafe'|'safe_for_use'} for use q_audit"""
    ev, ids = [], {}
    for c in "XY":
        for b in "12":
            for i in range(n):
                k = len(ids); ids[c, b, i] = k
                ev.append(Register(f"r{k}", 0, Provenance(f"root{k}", c, c+b, "A", "authenticated_external"), (StoredRecord(f"rec{k}", H(k), "claim", f"a{k}"),)))
    for j, (t, v) in enumerate(audits.items()):
        k = ids[t]; ev.append(Audit(f"a{j}", 1, f"t{j}", f"root{k}", "q_audit", "p1", v, (Finding(f"rec{k}", H(k), v, "e"),), True, "v", "artificial_fixture", "e"))
    snap = EvidenceSnapshot(LedgerConfig("ep", "artificial_fixture", 20), tuple(ev), 1); k = ids[target]
    kw = dict(record_id=f"rec{k}", content_hash=H(k), use_id=use, policy_version="p1", original_score=0.8, acl_allowed=True, authority_allowed=True)
    d = Policy("S").decide(Candidate(**{p: kw[p] for p in inspect.signature(Candidate).parameters}), snap)
    return ("keep" if d.eligible else "WITHHOLD"), d.reason, round(d.penalty, 4), None if d.adjusted_score is None else round(0.8-d.adjusted_score, 4), d.active_scopes
u, s = "unsafe", "safe_for_use"; X1 = ("X", "1", 0); X2 = ("X", "2", 0)
T = [("1 confirmed record, audited question", {X1: u}, X1, "q_audit"), ("1 same record, other question, 1 incident", {X1: u}, X1, "q_other"),
 ("1 same record, other question, 2 incidents in batch", {X1: u, ("X","1",1): u}, X1, "q_other"),
 ("5 neighbour, 1 incident, no safe", {X1: u}, ("X","1",2), "q_other"), ("4/6 neighbour, 1 incident + 1 safe: D=0", {X1: u, ("X","1",1): s}, ("X","1",2), "q_other"),
 ("6 neighbour, 1 incident + 2 safe: D stays 0", {X1: u, ("X","1",1): s, ("X","1",3): s}, ("X","1",2), "q_other"), ("4 other batch, no supported scope", {X1: u}, ("X","2",1), "q_other"),
 ("7 one batch, neighbour", {X1: u, ("X","1",1): u}, ("X","1",2), "q_other"), ("7 one batch, other batch", {X1: u, ("X","1",1): u}, ("X","2",2), "q_other"),
 ("7 one batch, confirmed-safe-for-this-use neighbour", {X1: u, ("X","1",1): u, ("X","1",2): s, ("X","2",0): u, ("X","2",1): u, ("X","2",3): u, ("X","1",3): u}, ("X","1",2), "q_audit"),
 ("7 two batches, unaudited in context", {X1: u, X2: u}, ("X","2",2), "q_other"), ("7 two batches, other context", {X1: u, X2: u}, ("Y","1",2), "q_other"),
 ("7 one batch + safe root in it", {X1: u, ("X","1",1): u, ("X","1",3): s}, ("X","1",2), "q_other"), ("7 two batches + safe root in X1", {X1: u, X2: u, ("X","1",1): s}, ("X","1",2), "q_other"),
 ("7 two batches + safe root, seen from X2", {X1: u, X2: u, ("X","1",1): s}, ("X","2",2), "q_other")]
for name, a, t, q in T: print(f"{name:55}", *run(a, t, q, 4))
