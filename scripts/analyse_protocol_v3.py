#!/usr/bin/env python3
"""Protocol v3 analysis (to be frozen with reports/PROTOCOL_V3_20261224.md; run ONCE on the held-out groups).

Primary family (Holm, alpha = 0.05, one-sided paired group bootstrap, 10,000 resamples, seed 20261224):
  H1  DisScope-1 no worse than B-1:        mean loss, non-oracle cells,  margin +1 point  (non-inferiority)
  H2  DisScope-1 better than Context-wide: mean loss, non-oracle cells,  margin 0         (superiority)
  H3  dilution winner better than its base: Xu, dilution cells, margin 0 (superiority), AND guard:
      on the false-flag cells, Xf and B each no more than 2 points below the base (point estimates)
  H4  DisScope-2 better than DisScope-1:    mean loss, false-flag cells,  margin 0         (superiority)
Loss L = Xu + (1 - Xf) per cell; cells weighted equally; groups resampled with replacement.
Method labels in the rows: B1 = B-1, C = Context-wide, B1c = DisScope-1, S = DisScope-2, and the winner's label.

  python scripts/analyse_protocol_v3.py --rows-root DIR --winner iso-B1 --out OUT
  python scripts/analyse_protocol_v3.py --dev-dry-run --winner iso-B1 --out OUT   # development rows (test of the code)
"""  # noqa: E501

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

SEED, RESAMPLES, ALPHA = 20261224, 10_000, 0.05
NON_ORACLE = [f"r3_{a}_{n}_{e}_T{T}" for a in ("uni", "fu", "am", "san") for n in ("loc2", "mix2")
              for e in ("e0", "e10") for T in (7, 14)]  # fmt: skip
DILUTION = [f"r4_dil{p}_T{T}" for p in (0, 2, 4) for T in (4, 8, 14)]
FALSE_FLAG = ([f"r2_flag_{n}_{a}" for n in ("loc2", "mix2", "mixcov4", "mixunc4") for a in ("one", "same", "ctx", "cross")]  # noqa: E501
              + [f"r2_rate_{n}_q{q}" for n in ("loc2", "mix2") for q in (10, 20, 30, 50)])  # fmt: skip  # noqa: E501
BASE_OF = {"iso-B1": "B1", "iso-S1": "B1c"}
MANIFEST_SHA = "research_data/protocol_v3_freeze_a3_20261225/manifest.sha256"  # A3 re-freeze (25 Dec 2026)


def weights(n_groups: int):
    rng = np.random.default_rng(SEED)
    return rng.multinomial(n_groups, np.full(n_groups, 1 / n_groups), size=RESAMPLES).astype(float)


def boot(d, W):
    mask = ~np.isnan(d)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (W * np.where(mask, d, 0)).sum(-1) / (W * mask).sum(-1)


def contrast(d, W, margin):
    """d: per-group differences (method minus comparator; lower is better). One-sided p for diff < margin."""  # noqa: E501
    draws = boot(d, W)
    return {"diff": float(np.nanmean(d)), "ci95": [float(x) for x in np.nanpercentile(draws, [2.5, 97.5])],  # noqa: E501
            "upper_one_sided_95": float(np.nanquantile(draws, 0.95)), "margin": margin,
            "p": float(np.mean(draws >= margin))}  # fmt: skip


def holm(p: dict, alpha=ALPHA) -> dict:
    order = sorted(p, key=lambda k: (p[k], k))
    m, run, stopped, out = len(order), 0.0, False, {}
    for i, k in enumerate(order):
        run = max(run, min(1.0, (m - i) * p[k]))
        reject = not stopped and p[k] <= alpha / (m - i)
        stopped = stopped or not reject
        out[k] = {"p_holm": run, "level": alpha / (m - i), "reject": reject}
    return out


def analyse(gv, groups: list[str], winner: str) -> dict:
    """gv(metric, cells, method) -> per-group mean over cells (np.array, NaN-aware). Metrics: xu, xf, b."""  # noqa: E501
    W = weights(len(groups))
    loss = lambda cells, m: gv("xu", cells, m) + 1 - gv("xf", cells, m)  # noqa: E731
    base = BASE_OF[winner]
    H = {
        "H1": contrast(loss(NON_ORACLE, "B1c") - loss(NON_ORACLE, "B1"), W, 0.01),
        "H2": contrast(loss(NON_ORACLE, "B1c") - loss(NON_ORACLE, "C"), W, 0.0),
        "H3": contrast(gv("xu", DILUTION, winner) - gv("xu", DILUTION, base), W, 0.0),
        "H4": contrast(loss(FALSE_FLAG, "S") - loss(FALSE_FLAG, "B1c"), W, 0.0),
    }
    guard = {m: float(np.nanmean(gv(m, FALSE_FLAG, winner) - gv(m, FALSE_FLAG, base))) for m in ("xf", "b")}  # noqa: E501
    hm = holm({k: v["p"] for k, v in H.items()})
    for k in H:
        H[k].update(hm[k])
        H[k]["pass"] = hm[k]["reject"] and (k != "H3" or all(v >= -0.02 - 1e-12 for v in guard.values()))  # noqa: E501
    H["H3"]["guard_false_flag"] = guard
    H["H3"]["winner"], H["H3"]["base"] = winner, base
    return {"groups": len(groups), "family": H}


def index_gv(idx):
    import r2_layouts_analysis as RA
    from ams.research.protocol_v2 import analysis as A

    metric = {"xu": RA.XU, "xf": RA.XF, "b": RA.B}

    def gv(m, cells, method):
        return np.nanmean(np.stack([A.group_values(idx, metric[m], [c], method) for c in cells]), axis=0)  # noqa: E501

    return gv


def main(argv=None):
    from ams.research.dynamic.models import check

    ap = argparse.ArgumentParser()
    ap.add_argument("--winner", required=True, choices=sorted(BASE_OF))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--rows-root", type=Path)
    ap.add_argument("--dev-dry-run", action="store_true")
    ap.add_argument("--approval", type=Path)
    ap.add_argument("--bundle", type=Path)
    a = ap.parse_args(argv)
    check(not a.out.exists(), "Refuse to overwrite an existing directory")
    check(a.dev_dry_run != bool(a.rows_root), "Give exactly one of --rows-root and --dev-dry-run")
    from ams.research.protocol_v2 import analysis as A
    from ams.research.workload.generator import read_rows

    if a.dev_dry_run:
        import aware_dev as AW
        import dil_defence_analysis as DA

        idx = A.index(DA.rows(), A.probe_info(read_rows(AW.R2.BUNDLE)))
        label = "DEVELOPMENT DRY RUN (tests the code; not a v3 result)"
    else:
        # Held-out: rows of the single v3 run; refused unless the owner's approval names this manifest.  # noqa: E501
        check(a.approval is not None and a.bundle is not None, "Held-out mode needs --approval and --bundle")  # noqa: E501
        appr = json.loads(a.approval.read_text())
        frozen = (Path(__file__).resolve().parents[1] / MANIFEST_SHA).read_text().split()[0]
        check(appr.get("approved_by") == "owner" and appr.get("protocol_v3_manifest_sha256") == frozen,  # noqa: E501
              "Approval does not name the frozen v3 manifest")  # fmt: skip
        from ams.research.protocol_v2 import ablations as AB

        def held_out_rows():
            for job in sorted(a.rows_root.glob("part*/T*/*")):
                if job.is_dir() and job.name != "prompt_mirror":
                    for r in AB._journal(job):
                        r["method"] = job.name.split("__")[0] if job.name.split("__")[0] != "default" else r["method"]  # noqa: E501
                        yield r

        idx = A.index(held_out_rows(), A.probe_info(read_rows(a.bundle)))
        label = "PROTOCOL V3 HELD-OUT, PRE-REGISTERED PRIMARY FAMILY"  # noqa: E501
    res = {"label": label, **analyse(index_gv(idx), list(idx.groups), a.winner)}
    a.out.mkdir(parents=True)
    (a.out / "primary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
