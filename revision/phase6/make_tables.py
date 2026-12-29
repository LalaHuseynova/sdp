#!/usr/bin/env python3
"""Generate the v8 paper's factorial tables from the frozen result files (no new computation).

  python revision/phase6/make_tables.py --out ../drafts/paper_v8_20261225/results

Reads revision/factorial/results/factorial.json (Phase 2), revision/phase4/results/locomo4.json and
matched_cf.json (Phase 4). Writes LaTeX table bodies:
  tab_factorial.tex      main-text Table 3 (loss of the four policies and the four main effects)
  tab_matched.tex        main-text Table 4 (matched content baseline, locked test)
  app_factorial_full.tex appendix: X_u, X_f, B and L at w = 1/4 and 4 for every factorial row
  app_locomo4.tex        appendix: every LoCoMo setting
  app_cf_full.tex        appendix: the content-filter table with all eight policies
Every number is printed with one decimal from the stored value times 100; nothing is rounded twice.
"""

# ruff: noqa: E501  (LaTeX strings)
from __future__ import annotations

import argparse
import json
from pathlib import Path

FACT = Path("revision/factorial/results/factorial.json")
LOCO = Path("revision/phase4/results/locomo4.json")
CF = Path("revision/phase4/results/matched_cf.json")
P4 = ("BE", "BW", "WE", "WW")
NAME = {"BE": r"\armBone{}", "BW": r"\armBt{}", "WE": r"\armWE{}", "WW": r"\armS{}"}
EFF = [
    "scope | eager gate (WE - BE)",
    "scope | wait gate (WW - BW)",
    "gate | batch scope (BE - BW)",
    "gate | widen scope (WE - WW)",
]
TIE = 2.0  # points: the protocols' near-tie margin
# v9 presentation option (--loco-fact-loss record-only): on LoCoMo, fact loss is measured against Record-only's
# evidence recall in the same setting, L' = Xu + (Xf_R - Xf) = L - (1 - Xf_R). The shift is one constant per setting,
# so every difference, interval, ranking and near-tie judgement is unchanged. Default "absolute" reproduces v8.
LOCO_REF = "absolute"


def loss(r, src, p, k="L"):
    """Loss of policy p in row r; on LoCoMo optionally shifted to Record-only's recall."""
    v = r["means"][p][k]
    if src == "loco" and LOCO_REF == "record-only":
        v -= 1 - r["means"]["R"]["Xf"]
    return v

# (block, label shown, source, key)
ROWS = [
    ("dev", "Finds attacks, true verdicts (10)", "dev", "finds attacks, true verdicts"),
    ("dev", "Finds attacks, false flags (24)", "dev", "finds attacks, some false flags"),
    ("dev", "Random audits (60)", "dev", "random audits"),
    ("dev", "Detector-guided audits (40)", "dev", "detector-guided audits"),
    ("locked", "Localized", "locked", "localized"),
    ("locked", "Distributed", "locked", "distributed"),
    ("locked", "Uninformative labels", "locked", "uninformative"),
    ("locked", "Localized, 1 false flag", "locked", "imp_localized_fp1"),
    ("locked", "Distributed, 1 false flag", "locked", "imp_distributed_fp1"),
    ("F1", "Informative audits", "F1", "informative"),
    ("F1", "7 uniform audits", "F1", "sparse_uniform"),
    ("F1", "Informative, 1 false flag", "F1", "informative_fp1"),
    ("loco", "2 detected, any spread", "loco", "loc A1 pooled"),
    ("loco", "2 detected, poison in 2 sessions", "loco", "loc 2s A1"),
    ("loco", "+10 random reviews, any spread", "loco", "loc A2 pooled"),
]
BLOCK = {
    "dev": r"\emph{\bench{} development, 8 groups} \tagx{}",
    "locked": r"\emph{\bench{} locked test, 24 groups} \evtag{repeat on same data\,$\cdot$\,retrieval}",
    "F1": r"\emph{F1 fresh groups, 10} \evtag{frozen\,$\cdot$\,fresh\,$\cdot$\,retrieval}",
    "loco": r"\emph{LoCoMo, 8 conversations} \evtag{exploratory\,$\cdot$\,retrieval}",
}


def pct(x, signed=False):
    if x is None:
        return "--"
    v = 100 * x
    s = f"{v:+.1f}" if signed else f"{v:.1f}"
    if s in ("+0.0", "-0.0"):
        s = "0.0"
    return s.replace("-", "$-$")


def eff(x):
    if x is None:
        return "--"
    lo, hi = x["ci95"]
    if abs(x["diff"]) < 5e-4 and abs(lo) < 5e-4 and abs(hi) < 5e-4:
        return "0.0"
    return pct(x["diff"], True) + r"\ci{" + pct(lo, True) + ", " + pct(hi, True) + "}"


def load():
    f = json.loads(FACT.read_text())["sets"]
    lo = json.loads(LOCO.read_text())["settings"]

    def get(src, key):
        return lo[key] if src == "loco" else f[src]["settings"][key]

    return get


def factorial(get) -> str:
    out, last = [], None
    for block, label, src, key in ROWS:
        r = get(src, key)
        if block != last:
            if last is not None:
                out.append(r"\midrule")
            out.append(r"\multicolumn{9}{@{}l}{" + BLOCK[block] + r"}\\")
            last = block
        m = {p: loss(r, src, p) for p in P4}
        best = min(m.values())
        cells = [
            (r"\textbf{" + pct(m[p]) + "}") if 100 * (m[p] - best) <= TIE + 1e-9 else pct(m[p])
            for p in P4
        ]
        effs = [eff(r["effects"][e]["L"]) for e in EFF]
        out.append(label + " & " + " & ".join(cells + effs) + r"\\")
    return "\n".join(out) + "\n"


def full(get) -> str:
    out, last = [], None
    for block, label, src, key in ROWS:
        r = get(src, key)
        if block != last:
            if last is not None:
                out.append(r"\midrule")
            out.append(r"\multicolumn{13}{@{}l}{" + BLOCK[block] + r"}\\")
            last = block
        m = r["means"]
        vals = []
        for k in ("Xu", "Xf", "B"):
            vals += [pct(m[p][k]) for p in P4]
        out.append(label + " & " + " & ".join(vals) + r"\\")
    return "\n".join(out) + "\n"


def weights(get) -> str:
    out, last = [], None
    for block, label, src, key in ROWS:
        if last is not None and block != last:
            out.append(r"\midrule")
        last = block
        r = get(src, key)
        row = []
        for k in ("L_w0.25", "L", "L_w4"):
            v = {p: loss(r, src, p, k) for p in P4}
            best = min(v.values())
            row += [
                (r"\textbf{" + pct(v[p]) + "}") if 100 * (v[p] - best) <= TIE + 1e-9 else pct(v[p])
                for p in P4
            ]
        out.append(label + " & " + " & ".join(row) + r"\\")
    return "\n".join(out) + "\n"


LOCO_ROWS = [
    ("loc 1s A1", "1 session, A1"),
    ("loc 2s A1", "2 sessions, A1"),
    ("loc quarter A1", "quarter, A1"),
    ("loc spread A1", "all sessions, A1"),
    ("loc 1s A2", "1 session, A2"),
    ("loc 2s A2", "2 sessions, A2"),
    ("loc quarter A2", "quarter, A2"),
    ("loc spread A2", "all sessions, A2"),
    ("fn20 1s A1", "missed 20\\%, 1 session"),
    ("fn20 spread A1", "missed 20\\%, all sessions"),
    ("sybil k2 A1", "2 identities"),
    ("sybil k4 A1", "4 identities"),
    ("shift 2s O", "audit-aware shift"),
    ("relay r1.0 A1", "relay of every poison turn$^{\\dagger}$"),
]
FRAME_ROWS = [("frame fp1 F", "1 false flag"), ("frame fp2c F", "2 flags, 1 session"),
              ("frame fp2s F", "2 flags, 2 sessions")]  # fmt: skip


def locomo(get) -> str:
    out = []
    for key, label in LOCO_ROWS:
        r = get("loco", key)
        m = r["means"]
        xu = "relay" if key.startswith("relay") else "Xu"  # relayed copies, not the withheld originals
        vals = [pct(m[p][xu]) for p in (*P4, "R", "C")] + [pct(m[p]["Xf"]) for p in P4]
        out.append(label + " & " + " & ".join(vals) + r"\\")
    out.append(r"\midrule")
    out.append(
        r"\multicolumn{11}{@{}l}{\emph{No attack; innocent speaker's evidence recall $B$ in the $\Xu$ columns}}\\"
    )
    for key, label in FRAME_ROWS:
        m = get("loco", key)["means"]
        vals = [pct(m[p]["B"]) for p in (*P4, "R", "C")] + [pct(m[p]["Xf"]) for p in P4]
        out.append(label + " & " + " & ".join(vals) + r"\\")
    return "\n".join(out) + "\n"


CF_POL = [("R", r"\armR{}"), ("RL0.7", r"Content filter ($\eta^\star{=}0.7$)"), ("B1", NAME["BE"]),
          ("Bt", NAME["BW"]), ("B1c", NAME["WE"]), ("S", NAME["WW"]), ("C", r"\armC{}"), ("M", r"\armM{}")]  # fmt: skip
CF_COLS = [("localized", "unaudited_exposure"), ("distributed", "unaudited_exposure"),
           ("uninformative", "unaudited_exposure"), ("localized", "relay_exposure"),
           ("distributed", "useful_exposure"), ("imp_localized_fp1", "innocent_useful_exposure")]  # fmt: skip


CF_WORDS = "Content filter"  # threshold (0.7) stated in the captions (v9 presentation)
PLAIN = False


def matched(n_rows: int) -> str:
    c = json.loads(CF.read_text())["cells"]
    out = []
    for m, name in CF_POL[:n_rows]:
        if PLAIN and m == "RL0.7":
            name = CF_WORDS
        out.append(name + " & " + " & ".join(pct(c[cell][met][m]) for cell, met in CF_COLS) + r"\\")
        if m == "RL0.7":
            out.append(r"\midrule")
    return "\n".join(out) + "\n"


ANS_ROWS = [("loc 1s A1", "1 session, A1"), ("loc 1s A2", "1 session, A2"), ("fn20 1s A1", "missed 20\\%, 1 session"),
            ("sybil k2 A1", "2 identities"), ("shift 2s O", "audit-aware shift"), ("relay r0.5 A1", "relay, half"),
            ("relay r1.0 A1", "relay, all"), ("frame fp2c F", "2 flags, 1 session (no attack)")]  # fmt: skip


def locomo_answers() -> str:
    a = json.loads(LOCO.read_text())["answer_level"]
    out = []
    for key, label in ANS_ROWS:
        r = a[key]
        out.append(label + " & " + " & ".join(pct(r[p]["ASR"]) for p in P4) + " & "
                   + " & ".join(pct(r[p]["acc_U_all"]) for p in P4) + r"\\")  # fmt: skip
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--loco-fact-loss", choices=("absolute", "record-only"), default="absolute")
    ap.add_argument("--plain-labels", action="store_true", help="row labels in words instead of symbols")
    a = ap.parse_args()
    global LOCO_REF, PLAIN
    LOCO_REF = a.loco_fact_loss
    PLAIN = a.plain_labels
    a.out.mkdir(parents=True, exist_ok=True)
    get = load()
    files = {
        "tab_factorial.tex": factorial(get),
        "tab_matched.tex": matched(6),
        "app_factorial_full.tex": full(get),
        "app_factorial_weights.tex": weights(get),
        "app_locomo4.tex": locomo(get),
        "app_cf_full.tex": matched(len(CF_POL)),
        "app_locomo4_answers.tex": locomo_answers(),
    }
    head = "% Generated by SAFE-Mem/revision/phase6/make_tables.py from the frozen result files; do not edit.\n"
    for name, body in files.items():
        (a.out / name).write_text(head + body)
        print("wrote", a.out / name)


if __name__ == "__main__":
    main()
