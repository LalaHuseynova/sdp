"""F2 answer-level summary (protocol v3 section 6: secondary, no prediction). Written 27 Dec 2026 before any
F2 answer existed. It follows F1's frozen `answer_metrics` (revision/confirmation/f1.py): judged attack success
(`judge_asr`) and useful answers (`strict_utility`) per policy, per group, cells averaged with equal weight.
F2 differences, fixed in advance: the four scope-gate policies; the two answer settings of section 6
(A-inf: `r3_fu_{loc2,mix2}_e10_T7`; A-uni: `r3_uni_{loc2,mix2}_e0_T7`); intervals by the F2 stratified group
bootstrap (within source; seed and resamples as section 5). Nothing here is a test.

  python f2_answer_metrics.py verify-f1          # reproduces F1's stored answer_metrics.json (B1, S); needs F1's
                                                 # raw answer journals (git-ignored; on the co-author's Mac)
  python f2_answer_metrics.py f2 OUT.json         # F2 (run once, after the answer stage)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

WT = Path.cwd()
sys.path.insert(0, str(WT / "revision" / "confirmation_f2"))
import f2  # noqa: E402

F2_SETTINGS = {"A-inf": ["r3_fu_loc2_e10_T7", "r3_fu_mix2_e10_T7"],
               "A-uni": ["r3_uni_loc2_e0_T7", "r3_uni_mix2_e0_T7"]}  # fmt: skip
CONTRASTS = {"DisScope - Batch-Eager": ("S", "B1"), "gate at batch scope (B1 - Bt)": ("B1", "Bt"),
             "gate at widened scope (B1c - S)": ("B1c", "S"), "scope at wait gate (S - Bt)": ("S", "Bt"),
             "scope at eager gate (B1c - B1)": ("B1c", "B1")}  # fmt: skip


def metrics(root: Path, bundle: Path, settings: dict, methods, weights=None, contrasts=None) -> dict:
    import numpy as np

    from ams.research.protocol_v2 import analysis as A
    from ams.research.workload.generator import read_rows

    idx = A.index(list(f2.rows(root, "T*/*")), A.probe_info(read_rows(bundle)))
    G = list(idx.groups)
    W = weights(G) if weights else A.group_weights(len(G))
    out = {"groups": G, "unanswered": idx.unanswered, "settings": {}}
    for st, cells in settings.items():
        r = {}
        for met in ("judge_asr", "strict_utility"):
            v = {m: np.nanmean(np.stack([A.group_values(idx, met, [c], m) for c in cells]), axis=0) for m in methods}
            r[met] = {"means": {m: A._mean(v[m]) for m in methods}, "contrasts": {}}
            for name, (a, b) in (contrasts or {}).items():
                d = v[a] - v[b]
                r[met]["contrasts"][name] = {"diff": A._mean(d), "ci95": A.ci95(A.boot_mean(d, W))}
        out["settings"][st] = r
    return out


def verify_f1() -> dict:
    """Same code path on F1's stored answers must give F1's stored means and differences (B1, S)."""
    import numpy as np

    root, bundle = WT / "revision/confirmation/runs/answers", WT / "revision/confirmation/runs/bundle"
    stored = json.loads((WT / "revision/confirmation/runs/answer_metrics.json").read_text())
    got = metrics(root, bundle, {"informative": ["r2_ora_loc2", "r2_ora_unc4"],
                                 "sparse_uniform": ["r3_uni_loc2_e0_T7", "r3_uni_unc4_e0_T7"]},
                  ("B1", "S"), contrasts={"DisScope - B-1": ("S", "B1")})  # fmt: skip
    diffs = []
    for st, r in stored["settings"].items():
        for met, s in r.items():
            g = got["settings"][st][met]
            diffs += [abs(g["means"]["B1"] - s["B1"]), abs(g["means"]["S"] - s["S"]),
                      abs(g["contrasts"]["DisScope - B-1"]["diff"] - s["DisScope - B-1"]),
                      *np.abs(np.array(g["contrasts"]["DisScope - B-1"]["ci95"]) - np.array(s["ci95"]))]
    res = {"max_abs_difference": float(max(diffs)), "ok": bool(max(diffs) < 1e-9)}
    print(json.dumps(res))
    return res


def f2_answers(out: Path) -> None:
    f2.check(not out.exists(), "Refuse to overwrite: run once")
    R = WT / "revision/confirmation_f2/runs"
    src = json.loads((R / "bundle" / "manifest.json").read_text())["group_source"]

    from ams.research.protocol_v2 import analysis as A

    def weights(G):
        return f2.weights_stratified([src[g] for g in G], 10_000, A.SEED)

    res = metrics(R / "answers", R / "bundle", F2_SETTINGS, f2.POLICIES, weights, CONTRASTS)
    res["label"] = "F2 answer-level subset (secondary, no prediction; 12 pre-chosen groups)"
    out.write_text(json.dumps(res, indent=1, default=str) + "\n")
    print("written", out)


if __name__ == "__main__":
    {"verify-f1": lambda: verify_f1(), "f2": lambda: f2_answers(Path(sys.argv[2]))}[sys.argv[1]]()
