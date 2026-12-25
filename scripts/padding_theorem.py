#!/usr/bin/env python3
"""Task 3: padding theorem, numbers and check against the dilution cells (DEVELOPMENT, EXPLORATORY, FREE).

A batch holds A poisoned and P benign (padding) roots among N auditable roots; T uniform audits without replacement;
true verdicts. Linear gate U >= alpha * S + beta (B-1: 2, 1; DisScope-2: 3, 2); optional safe cap c (S -> min(S, c)).

  python scripts/padding_theorem.py --out research_data/padding_theorem_20261224
"""  # noqa: E501

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

GATES = {"B-1 / DisScope-1": (2, 1), "DisScope-2": (3, 2)}


def reached(u, s, alpha, beta, cap=None):
    """cap: None (frozen gate), an int c (S -> min(S, c)) or "iso" (S counts only when U <= 1)."""
    if cap == "iso":
        return u >= alpha * (s if u <= 1 else 0) + beta
    return u >= alpha * (s if cap is None else min(s, cap)) + beta


def pi(N, A, P, T, alpha, beta, cap=None):
    """Exact Pr(gate reached) (Prop. H.1 for the batch scope, two inner classes)."""
    tot = 0
    for u in range(A + 1):
        for s in range(P + 1):
            r = T - u - s
            if 0 <= r <= N - A - P and reached(u, s, alpha, beta, cap):
                tot += math.comb(A, u) * math.comb(P, s) * math.comb(N - A - P, r)
    return tot / math.comb(N, T)


def tail_bound(N, A, P, T, alpha, beta):
    """pi <= Pr(S <= m), m = floor((A - beta) / alpha), S ~ Hypergeometric(N, P, T) (exact tail)."""
    if A < beta:
        return 0.0
    m = (A - beta) // alpha
    return sum(math.comb(P, s) * math.comb(N - P, T - s) for s in range(0, min(m, P) + 1)) / math.comb(N, T)  # noqa: E501


def closed_form_p(N, A, T, alpha, beta, eps):
    """Smallest P with T P / N >= m + sqrt(T ln(1/eps) / 2) (Hoeffding): sufficient padding."""
    m = (A - beta) // alpha
    return math.ceil(N / T * (m + math.sqrt(T * math.log(1 / eps) / 2)))


def floor(N, A, T, alpha, beta, c):
    """With a safe cap c, Pr(gate) >= Pr(U >= alpha c + beta) for every P; with "iso", Pr(U >= max(2, beta))."""  # noqa: E501
    k = max(2, beta) if c == "iso" else alpha * c + beta
    return sum(math.comb(A, u) * math.comb(N - A, T - u) for u in range(k, A + 1)) / math.comb(N, T)


def p_star(N, A, T, alpha, beta, eps, cap=None):
    for P in range(0, N - A + 1):
        if pi(N, A, P, T, alpha, beta, cap) <= eps:
            return P
    return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=False)
    R = json.loads(Path("research_data/s_phase_dev_20261223/analysis.json").read_text())["dilution"]
    # an unaudited scored attack's batch holds 3 other poison roots; the T audits fall on the other 33 roots  # noqa: E501
    N, A = 33, 3
    check = {}
    for T in (4, 8, 14):
        for lab, m, (al, be), cap in [("B-1", "B1", GATES["B-1 / DisScope-1"], None), ("DisScope-2", "S", GATES["DisScope-2"], None),  # noqa: E501
                                      ("safe-blind B-1", "B1SB", GATES["B-1 / DisScope-1"], 0), ("safe-blind DisScope-2", "SB", GATES["DisScope-2"], 0)]:  # noqa: E501
            for p in (0, 2, 4):
                xr = R[str(T)]["R"]["xu"][str(p)]
                check[f"{lab} T{T} p{p}"] = {"predicted_xu": xr * (1 - pi(N, A, p, T, al, be, cap)),
                                             "measured_xu": R[str(T)][m]["xu"][str(p)]}  # fmt: skip
    dev = [abs(v["predicted_xu"] - v["measured_xu"]) for v in check.values()]
    table = {}
    for lab, (al, be) in GATES.items():
        for T in (4, 8, 14, 20):
            for eps in (0.1, 0.05, 0.01):
                table[f"{lab} T{T} eps{eps}"] = {
                    "pi_P0": pi(N, A, 0, T, al, be), "P_star": p_star(N, A, T, al, be, eps),
                    "closed_form_P": closed_form_p(N, A, T, al, be, eps),
                    **{f"floor_cap{c}": floor(N, A, T, al, be, c) for c in (0, 1, 2, "iso")},
                    **{f"P_star_cap{c}": p_star(N, A, T, al, be, eps, c) for c in (0, 1, 2, "iso")}}  # fmt: skip  # noqa: E501
    res = {"setting": {"N": N, "A": A, "note": "N, A exclude the unaudited scored attack itself"},
           "check_vs_dilution": check, "max_abs_deviation": max(dev), "mean_abs_deviation": sum(dev) / len(dev),  # noqa: E501
           "p_star_table": table}  # fmt: skip
    (a.out / "padding.json").write_text(json.dumps(res, indent=1))
    print("max |pred - meas| =", round(100 * max(dev), 1), "points; mean", round(100 * sum(dev) / len(dev), 1))  # noqa: E501
    for k, v in table.items():
        if "eps0.05" in k:
            print(k, {x: (round(y, 3) if isinstance(y, float) else y) for x, y in v.items()})


if __name__ == "__main__":
    main()
