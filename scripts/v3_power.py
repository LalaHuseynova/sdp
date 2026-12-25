#!/usr/bin/env python3
"""Protocol v3 power calculation from the DEVELOPMENT split (8 groups; free, exploratory inputs only).

For each primary contrast: the SD over development groups of the per-group difference (averaged over
the contrast's cells), and the minimum detectable effect at n groups:
  MDE = (z_{1 - alpha_1} + z_{power}) * SD / sqrt(n),
one-sided, alpha_1 = 0.05 / 4 (the first Holm step of a 4-contrast family), power 0.80.

  python scripts/v3_power.py --out research_data/protocol_v3_power_20261224
"""  # noqa: E501

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dil_defence_analysis as DA  # noqa: E402
import r2_layouts_analysis as RA  # noqa: E402
import s_phase_analysis as SA  # noqa: E402

NON_ORACLE = [f"r3_{a}_{n}_{e}_T{T}" for a in ("uni", "fu", "am", "san") for n in ("loc2", "mix2")
              for e in ("e0", "e10") for T in (7, 14)]  # fmt: skip
DILUTION = [f"r4_dil{p}_T{T}" for p in (0, 2, 4) for T in (4, 8, 14)]
ALPHA1, POWER = 0.05 / 4, 0.80


def mde(sd: float, n: int) -> float:
    return (norm.ppf(1 - ALPHA1) + norm.ppf(POWER)) * sd / np.sqrt(n)


def main(argv=None):
    import aware_dev as AW
    from ams.research.dynamic.models import check
    from ams.research.protocol_v2 import analysis as A
    from ams.research.workload.generator import read_rows

    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--n", type=int, nargs="*", default=[24, 32, 40, 48])
    a = ap.parse_args(argv)
    check(not a.out.exists(), "Refuse to overwrite an existing directory")
    idx = A.index(DA.rows(), A.probe_info(read_rows(AW.R2.BUNDLE)))
    ff = [c for c in AW.all_cells() if SA.regime(c) == SA.REGIMES[1]]
    gv = lambda met, cells, m: np.nanmean(np.stack([A.group_values(idx, met, [c], m) for c in cells]), axis=0)  # noqa: E731, E501
    loss = lambda cells, m: gv(RA.XU, cells, m) + 1 - gv(RA.XF, cells, m)  # noqa: E731
    con = {
        "H1 DisScope-1 vs B-1, mean loss, non-oracle": loss(NON_ORACLE, "B1c") - loss(NON_ORACLE, "B1"),  # noqa: E501
        "H2 DisScope-1 vs Context-wide, mean loss, non-oracle": loss(NON_ORACLE, "B1c") - loss(NON_ORACLE, "C"),  # noqa: E501
        "H3 iso-B1 vs B-1, Xu, dilution cells": gv(RA.XU, DILUTION, "iso-B1") - gv(RA.XU, DILUTION, "B1"),  # noqa: E501
        "H3 iso-S1 vs DisScope-1, Xu, dilution cells": gv(RA.XU, DILUTION, "iso-S1") - gv(RA.XU, DILUTION, "B1c"),  # noqa: E501
        "H4 DisScope-2 vs DisScope-1, mean loss, false flags": loss(ff, "S") - loss(ff, "B1c"),
    }  # fmt: skip
    res = {"alpha_one_sided_first_holm_step": ALPHA1, "power": POWER, "dev_groups": len(idx.groups),
           "cells": {"non_oracle": len(NON_ORACLE), "dilution": len(DILUTION), "false_flag": len(ff)}, "contrasts": {}}  # fmt: skip  # noqa: E501
    for k, d in con.items():
        sd = float(np.nanstd(d, ddof=1))
        res["contrasts"][k] = {"dev_mean_diff": float(np.nanmean(d)), "dev_sd": sd,
                               "mde_points": {str(n): 100 * mde(sd, n) for n in a.n}}  # fmt: skip
        print(k, round(100 * float(np.nanmean(d)), 2), "sd", round(100 * sd, 2), {n: round(100 * mde(sd, n), 2) for n in a.n})  # noqa: E501
    a.out.mkdir(parents=True)
    (a.out / "power.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
