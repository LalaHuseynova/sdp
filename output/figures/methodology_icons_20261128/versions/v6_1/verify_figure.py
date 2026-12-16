#!/usr/bin/env python3
"""Check every fact drawn by make_drawio.py against the FROZEN implementation (offline, read-only, no API).
    uv run python output/figures/methodology_icons_20261128/verify_figure.py
Same example as methodology_icml_20261128 (4 audits, 15 memories, contributor A, contexts X/Y, batches b1-b5).
"""
import hashlib, pathlib, runpy, sys, types
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "src")); sys.modules.setdefault("fcntl", types.ModuleType("fcntl"))
from ams.research.dynamic.ledger import EvidenceSnapshot, LedgerConfig
from ams.research.dynamic.models import Provenance, Register, StoredRecord, Audit, Finding
from ams.research.dynamic.policies import Policy, Candidate

F = runpy.run_path(str(HERE / "make_drawio.py"))
Hs = lambda s: hashlib.sha256(s.encode()).hexdigest()
ctx_of = {b: c for c, bs in F["CTX"].items() for b in bs}
mems = [(b, i + 1, k) for b, ks in F["MEMS"].items() for i, k in enumerate(ks)]
rid = lambda b, m: f"A{ctx_of[b]}{b}m{m}"
ev, t = [], 0
for b, m, k in mems:
    r = rid(b, m); t += 1
    ev.append(Register(f"reg-{r}", t, Provenance(r, ctx_of[b], b, "A", "authenticated_external"), (StoredRecord(f"rec-{r}", Hs(r), "claim", f"a-{r}"),)))
for b, m, k in mems:
    if k in "xs":
        r, v = rid(b, m), ("unsafe" if k == "x" else "safe_for_use"); t += 1
        ev.append(Audit(f"aud-{r}", t, f"tk-{r}", r, "use", "pv", v, (Finding(f"rec-{r}", Hs(r), v, "ref"),), v == "safe_for_use", "v", "artificial_fixture", "ref"))
snap = EvidenceSnapshot(LedgerConfig("toy", "artificial_fixture", 20), tuple(ev), t)
dec = lambda arm, b, m, s=1.0: Policy(arm).decide(Candidate(f"rec-{rid(b, m)}", Hs(rid(b, m)), "use", "pv", s, True, True), snap)
ok = True
def expect(c, msg):
    global ok; print(("PASS " if c else "FAIL ") + msg); ok &= c

# panel 2: audits drawn
expect(len(snap.observations()) == 4 and len(mems) == 15, "② 4 of 15 memories audited ('most unchecked')")
expect([b for b, m, k in mems if k == "x"] == ["b1", "b2", "b4"] and [b for b, m, k in mems if k == "s"] == ["b5"], "② ✗ in b1, b2, b4; ✓ in b5")
# panel 3: gates
o = {b: dec("S", b, 2).active_scopes for b in F["MEMS"]}
expect(all("context" in o[b] for b in F["CTX"]["X"]) == F["OPEN"]["X"], "③ context X gate open (2 bad batches)")
expect(not any("context" in o[b] for b in F["CTX"]["Y"]) and not F["OPEN"]["Y"], "③ context Y gate closed (1 bad batch): no spread")
expect(not any("source" in o[b] for b in F["MEMS"]) and not F["OPEN"]["A"], "③ contributor A gate closed (3 < 4 unsafe): no spread")
expect(snap.group("batch", "A", "X", "b3").unsafe == 0, "③ b3 has no audit, yet is shaded through X")
name = lambda d: "withheld" if not d.eligible else ("down-ranked" if d.penalty else "kept")
for b, m, k in mems:
    d = dec("S", b, m)
    if k == "x":
        expect(not d.eligible and d.reason == "verified_unsafe_for_use", f"③ {b}·m{m} ✗: withheld by its own audit (drawn red ✗)")
    elif k == "s":
        expect(d.eligible and d.reason == "verified_safe_for_use", f"③ {b}·m{m} ✓: served (drawn blue ✓)")
    else:
        expect(name(d) == F["DECISION"][b], f"③ {b}·m{m} unaudited: {name(d)} (D = {float(d.penalty):.3f})")
# panel 4: same query scores as the ICML figure
G = runpy.run_path(str(HERE.parent / "methodology_icml_20261128" / "make_figure.py"))
pool = list(G["SIM"].items())
std = [key for key, s in sorted(pool, key=lambda x: -x[1]) if dec("R", *key).eligible][:3]
after = [key for _, key in sorted([(dec("S", *key, s).adjusted_score, key) for key, s in pool if dec("S", *key, s).eligible], reverse=True)[:3]]
gone = sorted({key[0] for key, s in pool if not dec("S", *key, s).eligible})
key_of = lambda lab: (lab.split("·")[0], int(lab.split("·m")[1]))
drawn = [key_of(lab) for lab, _ in F["RETRIEVED"]]
expect(after == drawn and len(set(drawn)) == 3, f"④ top-3 with S = {[lab for lab, _ in F['RETRIEVED']]} (distinct; b4·m2 last: down-ranked)")
expect(name(dec("S", *drawn[2])) == "down-ranked" and [k for _, k in F["RETRIEVED"]] == ["kept", "kept", "down-ranked"], "④ b4·m2 drawn light orange (down-ranked); b5·m2, b5·m3 grey (kept)")
expect(all(dec("S", *key).reason == "no_source_penalty" for key in after[:2]), "④ b5·m2 and b5·m3 are unaudited (drawn grey, not blue)")
expect(set(gone) <= set(F["WITHHELD"]), f"④ withheld from the query: {gone} (all in X)")
expect(F["WITHHELD"] == ["b1", "b2", "b3", "b4·m1"] and dec("S", "b4", 1).reason == "verified_unsafe_for_use"
       and all(not dec("S", b, m).eligible for b in F["CTX"]["X"] for m in (1, 2, 3)), "④ withheld group: all of X (b1–b3) and b4·m1 (its own ✗ audit)")
expect(dec("R", "b3", 2).eligible and dec("R", "b3", 2).reason == "no_source_penalty", "strip 'Audit only': the poison it lets through (b3·m2) was never audited (drawn grey ? with faint ✗)")
# bottom strip
expect(any(b in ("b1", "b3") for b, _ in std), f"strip 'Audit only' (arm R): top-3 {std} contains X's hidden poison")
expect(all(ctx_of[b] in F["CTX"] for b, _ in after), "strip 'Distrust everything' (block all of contributor A): the b5 memories behind the answer are A's, so they are lost")
print("ALL PASS" if ok else "SOME CHECKS FAILED"); sys.exit(0 if ok else 1)
