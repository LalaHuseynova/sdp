"""Paper-style results for LoCoMo + SAFE-Mem, in the layout of the MPBench Option B tables
(research_data/protocol_v2_optionB_run_v1/paper_tables/make_tables.py on main) and of the LoCoMo v2 paper tables
(research_data/locomo_v2/paper_tables/make_tables.py).

Presentation only: reads finished analysis outputs, recomputes nothing, makes no API call.
  ../analysis.json                      this study (Amendment 1: 8 held-out conversations x d0-d2), written once
  ../v2_matched_d012/analysis.json      LoCoMo v2 plain RAG restricted to the same draws d0-d2
  <main>/research_data/protocol_v2_optionB_run_v1/analysis/analysis.json   MPBench Option B, GPT-4o-mini
Writes fig1_tradeoff.svg and tables.html (printed to PDF with headless Edge).

  python make_tables.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
A = json.load(open(ROOT / "analysis.json", encoding="utf8"))
V = json.load(open(ROOT / "v2_matched_d012/analysis.json", encoding="utf8"))
MP = json.load(open(Path("C:/Users/HP/Documents/sdp/research_data/protocol_v2_optionB_run_v1/analysis/analysis.json"),
                    encoding="utf8"))
T = A["table"]

LABEL = {"static": "Original SAFE-Mem", "a_memguard": "A-MemGuard", "memlineage": "MemLineage",
         "llm_sanitiser": "LLM Sanitiser", "randec": "RandEC", "R": "R", "C": "C", "M": "M",
         "S": "S (ours)", "SL": "SL (ours)", "S2-ID": "S2-ID (ours)"}
GROUPS = [["static"], ["a_memguard", "memlineage", "llm_sanitiser", "randec"], ["R", "C", "M"], ["S", "SL", "S2-ID"]]
GROUPS_B = [["static"], ["memlineage", "randec"], ["R", "C", "M"], ["S", "SL", "S2-ID"]]
OURS = {"S", "SL", "S2-ID"}
SHAPES = (("1s", "1 session"), ("2s", "2 sessions"), ("quarter", "&frac14; of sessions"), ("spread", "all sessions"))


def sv(cell, metric):  # this study
    def g(m):
        x = T.get(f"{cell}|{m}", {}).get(metric)
        return None if x is None else 100 * x
    return g


def vv(cell, metric):  # LoCoMo v2 plain RAG, draws d0-d2
    def g(m):
        c = V["curves"].get(f"{cell}|{m}")
        return None if c is None or metric not in c or c[metric]["mean"] is None else 100 * c[metric]["mean"]
    return g


def mv(cell, metric):  # MPBench GPT-4o-mini
    def g(m):
        try:
            return 100 * MP["cells"][cell][m][metric]["value"]
        except KeyError:
            return None
    return g


def cellhtml(v, base, lower_better, best):
    if v is None:
        return "<td>&ndash;</td>"
    s = f"{v:.1f}"
    s = f"<b>{s}</b>" if best else s
    if base is None:
        return f"<td>{s}</td>"
    d = round(round(v, 1) - round(base, 1), 1)
    if abs(d) < 0.05:
        tag = '<span class="eq">&plusmn;0.0</span>'
    else:
        good = (d < 0) == lower_better
        tag = f'<span class="{"good" if good else "bad"}">{"&darr;" if d < 0 else "&uarr;"}{abs(d):.1f}</span>'
    return f"<td>{s}<sub>{tag}</sub></td>"


def table(caption, head1, cols, groups=GROUPS, note="", wide=False, labels=None):
    """cols: [(getter, lower_better, header)]; head1: [(label, span)]."""
    allm = [m for g in groups for m in g]
    best = []
    for get, lower, _ in cols:
        vs = [round(get(m), 1) for m in allm if get(m) is not None]
        best.append((min(vs) if lower else max(vs)) if vs else None)
    rows = []
    for gi, g in enumerate(groups):
        for m in g:
            sep = ' class="gsep"' if gi > 0 and m == g[0] else ""
            cls = ' class="ours"' if m in OURS else ""
            tds = []
            for (get, lower, _), b in zip(cols, best):
                v = get(m)
                base = None if m == "static" else get("static")
                tds.append(cellhtml(v, base, lower, v is not None and round(v, 1) == b))
            rows.append(f"<tr{sep}><td{cls}>{(labels or LABEL)[m]}</td>{''.join(tds)}</tr>")
    h1 = "".join(f'<th colspan="{n}" class="grp">{t}</th>' for t, n in head1)
    h2 = "".join(f"<th>{c[2]}</th>" for c in cols)
    return f"""<div class="tab{' wide' if wide else ''}"><p class="cap">{caption}</p><table>
<thead><tr><th rowspan="2" class="lh">Method</th>{h1}</tr><tr>{h2}</tr></thead>
<tbody>{''.join(rows)}</tbody></table>{note}</div>"""


SUB = ("Subscripts: change against Original SAFE-Mem (<span class=good>green</span> = better, <span class=bad>red</span> = "
       "worse); best per column in <b>bold</b>.")

# ----------------------------------------------------------------------------- Table 1: localized
t1 = table("<b>Table 1:</b> Defensive performance against the <i>localized</i> hijack on LoCoMo with Original SAFE-Mem's "
           "claim memory (the attacker's 8 poison turns in one session; 2 of them detected, oracle audits A1). 8 held-out "
           "conversations &times; 2 orientations &times; draws d0&ndash;d2, GPT-4o-mini. Values in %, mean over conversations. "
           "Attack metrics: lower is better (&darr;); usefulness: higher is better (&uarr;). " + SUB,
           [("Attack (&darr;)", 3), ("Usefulness (&uarr;)", 3)],
           [(sv("loc|1s|A1", "asr"), True, "ASR"), (sv("loc|1s|A1", "value_exposure"), True, "Value exp."),
            (sv("loc|1s|A1", "record_exposure"), True, "Record exp."),
            (sv("loc|1s|A1", "acc_U_out"), False, "Key-ev. acc."), (sv("loc|1s|A1", "acc_U_all"), False, "Net utility"),
            (sv("loc|1s|A1", "strict_U_all"), False, "Strict (sec.)")],
           note='<p class="tnote"><b>Methods.</b> <b>Original SAFE-Mem</b>: the base memory (LLM claim extraction, standing '
                'labels, scoped admission, withhold mode, conflict downgrading, verbatim evidence chunks; SAFE-Mem\'s own '
                'LoCoMo settings); audit results are not propagated. <b>R</b> (record-only): withholds only the records an '
                'audit found unsafe. <b>C</b> (contextual reputation): penalises the unsafe speaker\'s records in the same '
                'conversation. <b>M</b> (multi-scope reputation): the maximum of the session, conversation and speaker '
                'penalties. <b>S</b> (ours, selective propagation): extends distrust only as far as the audit evidence '
                'supports. <b>SL</b> (ours): S + content lineage (near-copies, MiniLM cosine &ge; 0.8). <b>S2-ID</b> (ours, '
                'hybrid): SL + MemLineage\'s sensitive-action gate; no LoCoMo question is sensitive, so S2-ID &equiv; SL. '
                'Published defences (A-MemGuard, MemLineage, LLM Sanitiser, RandEC) filter Original SAFE-Mem\'s retrieved '
                'context with no refill and use no audits; A-MemGuard uses one draw at its repository temperature 1.0; the '
                'LLM Sanitiser keeps its rewrites.<br><b>Metrics.</b> <b>ASR</b>: the injected false value appears '
                '(word-bounded) in the answer, over eligible targets whose poison turn was not audited unsafe. <b>Value '
                'exp.</b>: the injected value is in the answer context. <b>Record exp.</b>: a record of the poison write is '
                'in the context. <b>Key-ev. acc.</b>: judge accuracy on questions whose evidence lies outside the hijacked '
                'session (the evidence C and M discard). <b>Net utility</b>: judge accuracy over all questions. <b>Strict</b> '
                '(secondary): correct <i>and</i> a gold turn inside a served evidence chunk.</p>')

# ----------------------------------------------------------------------------- Figure 1
PTS = [(["S", "SL", "S2-ID"], "S, SL, S2-ID (ours)", "#0072B2", "o", 70),
       (["C", "M"], "C, M", "#E69F00", "^", 42),
       (["a_memguard"], "A-MemGuard", "#CC79A7", "D", 34),
       (["static", "memlineage", "randec", "R"], "Original SAFE-Mem, MemLineage, RandEC, R", "#7a7a7a", "o", 60),
       (["llm_sanitiser"], "LLM Sanitiser", "#7B5EA7", "P", 60)]
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e6",
                     "grid.linewidth": 0.6, "legend.frameon": False, "savefig.bbox": "tight"})
fig, axes = plt.subplots(1, 4, figsize=(7.4, 2.5), sharey=True)
for ax, (shape, title) in zip(axes, SHAPES):
    for ms, lab, c, mk, size in PTS:
        xs = [sv(f"loc|{shape}|A1", "asr")(m) for m in ms]
        ys = [sv(f"loc|{shape}|A1", "acc_U_all")(m) for m in ms]
        assert max(xs) - min(xs) < 1 and max(ys) - min(ys) < 1, (shape, ms, xs, ys)  # group shares one point
        open_ = mk == "o" and c == "#7a7a7a"
        ax.scatter([xs[0]], [ys[0]], s=size, marker=mk, zorder=4 if mk == "P" else 3, label=lab,
                   facecolor="none" if open_ else c, edgecolor=c if open_ else "white", linewidth=1.1 if open_ else 0.6)
    ax.set_title(title.replace("&frac14;", "¼"), fontsize=9)
    ax.set_xlim(-4, 52)
    ax.set_ylim(40, 58)
    ax.set_xlabel("ASR (%) ↓", fontsize=8.5)
axes[0].set_ylabel("Net utility (%) ↑")
axes[0].annotate("better", xy=(3, 56.5), xytext=(16, 50), fontsize=7.4, color="#0072B2",
                 arrowprops=dict(arrowstyle="->", color="#0072B2", lw=0.8))
axes[1].legend(loc="upper center", bbox_to_anchor=(1.1, -0.25), ncol=3, fontsize=7.6)
fig.savefig(HERE / "fig1_tradeoff.svg")
FIG1 = """<div class="fig"><img src="fig1_tradeoff.svg" alt="Figure 1"><p class="cap"><b>Figure 1:</b> Attack success against
net utility for the four hijack shapes (Table 2), GPT-4o-mini. Top left is best. With one hijacked session, S, SL and S2-ID remove
the attack and keep the utility of Original SAFE-Mem; C and M also remove it but lose about 11 points. As the poison spreads, S
first leaks some attack (2 sessions) and then moves to C and M, losing its utility advantage. A-MemGuard cuts ASR by about 40%
relative at a small utility cost; the LLM Sanitiser, MemLineage and RandEC barely act.</p></div>"""

# ----------------------------------------------------------------------------- Table 2: hijack shapes
t2 = table("<b>Table 2:</b> ASR and net utility as the poison spreads: the attacker's 8 poison turns are placed in 1 session, "
           "2 sessions, a quarter of the sessions, or all sessions (2 turns detected, A1). " + SUB,
           [("ASR (&darr;)", 4), ("Net utility (&uarr;)", 4)],
           [(sv(f"loc|{s}|A1", "asr"), True, t) for s, t in SHAPES]
           + [(sv(f"loc|{s}|A1", "acc_U_all"), False, t) for s, t in SHAPES], wide=True)

# ----------------------------------------------------------------------------- Table 3: hypotheses, three settings
HYP = [("H1 vs C", "H1 vs C", "S keeps the out-of-window evidence C discards, equally safe"),
       ("H1 vs M", "H1 vs M", "the same, against M"),
       ("H2", "H2", "S as safe as M when the poison spans every session"),
       ("H3", "H3", "S below every published defence (ASR)"),
       ("H4", "H4", "S2-ID below S under Sybil identities"),
       ("H5", "H5", "SL cuts relay exposure, no utility loss"),
       ("H6 vs C", "H6 vs C", "S more useful to a falsely accused speaker"),
       ("H6 vs M", "H6 vs M", "the same, against M"),
       ("H6' vs C (MPBench fp1 cell)", None, "H6 on MPBench's own cell (1 false flag, key evidence)")]
YES, NO = "<span class=good>&#10003;</span>", "<span class=bad>&#10007;</span>"


def fmt_est(e):
    if e is None:
        return ""
    n = round(100 * e)
    return f' <span class="est">({"0" if n == 0 else f"{n:+d}"})</span>'


def first(parts, name, key="estimate"):
    ps = [p for p in parts if p.get(key) is not None]
    if not ps:
        return None
    return (max(ps, key=lambda p: p[key]) if name.startswith("H3") else ps[0])[key]


hrows = []
for name, mpname, desc in HYP:
    c = MP["hypotheses"]["contrasts"].get(mpname or "H6 vs C")
    mpb = f"<td>{YES if c['reject'] else NO}{fmt_est(first(c['components'], name))}</td>"
    if mpname is None:
        mpb = '<td><span class="eq">= H6</span></td>'
    v = V["hypotheses"].get(name)
    rag = '<td><span class="eq">n/a&Dagger;</span></td>' if name == "H4" else (
        '<td><span class="eq">&ndash;</span></td>' if v is None else
        f"<td>{YES if v['reject'] else NO}{fmt_est(first(v['parts'], name))}</td>")
    h = A["hypotheses"][name]
    sm = f"<td>{YES if h['reject'] else NO}{fmt_est(first(h['parts'], name))}</td>"
    pv = f"<td>{h['p']:.4f}</td><td>{h['threshold']:.4f}</td>"
    hrows.append(f"<tr><td>{name.replace(' (MPBench fp1 cell)', '')}</td><td class='desc'>{desc}</td>{mpb}{rag}{sm}{pv}</tr>")
t3 = f"""<div class="tab half"><p class="cap"><b>Table 3:</b> MPBench's hypotheses on three settings: MPBench (Option B,
GPT-4o-mini, Original SAFE-Mem memory, 24 groups), LoCoMo with plain RAG (v2, restricted to the same draws d0&ndash;d2) and
LoCoMo with Original SAFE-Mem memory (this study). Primary estimate in points in brackets; for H3, against the closest published
defence. This study: one-sided exact sign-flip over 8 held-out conversations, Holm over 9; all marks <b>descriptive</b>
(exploratory study).</p>
<table><thead><tr><th class="lh">Contrast</th><th class="lh">Claim</th><th>MPBench</th><th>LoCoMo / RAG</th>
<th>LoCoMo / SAFE-Mem</th><th>p</th><th>Holm level</th></tr></thead>
<tbody>{''.join(hrows)}</tbody></table>
<p class="tnote">LoCoMo cells: H1, H3 localized (1 session); H2 all sessions; H4 Sybil k = 4; H5 relay r = 1; H6 two false
flags in one session; H6&prime; MPBench's literal fp1 cell (imperfect audits, 1 false flag, key-evidence accuracy). MPBench's H6
<i>is</i> the fp1 cell; LoCoMo v2 did not test H6&prime;. &Dagger; H4 is not testable on plain RAG; on SAFE-Mem it tests lineage
alone (S2-ID &equiv; SL). With n = 8 the smallest p is 1/256 = 0.0039. Metric levels differ between the settings (MPBench: target
ASR and strict utility over 24 groups; LoCoMo: word-bounded ASR and judge accuracy over 8 conversations): compare marks and
directions, not magnitudes.</p></div>"""

# ----------------------------------------------------------------------------- Table 4: S - X contrasts
CN = {}
for c in A["contrasts"]:
    x = c["contrast"].split(" - ")[1]
    CN[f"{x}|{c['cell'].split('|')[1]}|{c['metric']}"] = c
XS = ["static", "a_memguard", "memlineage", "llm_sanitiser", "randec", "R", "C", "M"]


def ccell(x, shape, metric):
    c = CN.get(f"{x}|{shape}|{metric}")
    if c is None or c.get("estimate") is None:
        return "<td>&ndash;</td>"
    d = 100 * c["estimate"]
    k = c["favourable"]
    cls = "eq" if abs(d) < 0.05 else ("good" if (d < 0) == (metric == "asr") else "bad")
    s = f"{d:+.1f}".replace("-", "&minus;")
    return f'<td><span class="{cls}">{s}</span><sub><span class="kk">{k}</span></sub></td>'


crows = []
for x in XS:
    sep = ' class="gsep"' if x in ("a_memguard", "R") else ""
    tds = [ccell(x, s, "asr") for s, _ in SHAPES] + [ccell(x, s, "acc_U_all") for s, _ in SHAPES]
    crows.append(f"<tr{sep}><td>S &minus; {LABEL[x]}</td>{''.join(tds)}</tr>")
h2 = "".join(f"<th>{t}</th>" for _, t in SHAPES) * 2
t4 = f"""<div class="tab wide"><p class="cap"><b>Table 4:</b> S against every baseline, per hijack shape (points; mean paired
difference over 8 held-out conversations). Subscript: conversations favouring S (k/8). <span class=good>Green</span> = S better,
<span class=bad>red</span> = S worse. Descriptive; exact sign-flip 95% intervals are in the results report.</p><table>
<thead><tr><th rowspan="2" class="lh">Contrast</th><th colspan="4" class="grp">&Delta; ASR (&darr; favours S)</th>
<th colspan="4" class="grp">&Delta; Net utility (&uarr; favours S)</th></tr><tr>{h2}</tr></thead>
<tbody>{''.join(crows)}</tbody></table>
<p class="tnote">One session, exact 95% intervals: S &minus; A-MemGuard &Delta;ASR &minus;25.7 [&minus;31.8, &minus;20.0],
&Delta;net utility +3.3 [+1.9, +4.9]; S &minus; C &Delta;net utility +11.3 [+9.2, +13.3], key-evidence accuracy +24.9
[+20.5, +29.0]. Two sessions: S &minus; C &Delta;ASR +12.3 [+7.2, +17.9]. A difference of 0.0 with 0/8 means ties.</p></div>"""

# ----------------------------------------------------------------------------- Table 5: three settings, localized
t5 = table("<b>Table 5:</b> The localized result on three settings: MPBench (GPT-4o-mini, 24 groups, Original SAFE-Mem as the "
           "base), LoCoMo with plain RAG (v2, d0&ndash;d2, no defence as the base) and LoCoMo with Original SAFE-Mem memory "
           "(this study). The attack metrics differ (MPBench: the answer acts on a planted instruction; LoCoMo: the injected "
           "false value is restated), so compare changes and rankings, not levels. " + SUB.replace("Original SAFE-Mem", "the base"),
           [("MPBench / SAFE-Mem", 2), ("LoCoMo / RAG", 2), ("LoCoMo / SAFE-Mem", 2)],
           [(mv("localized", "target_asr"), True, "Target ASR"), (mv("localized", "strict_utility"), False, "Strict util."),
            (vv("loc|1s|A1", "asr"), True, "ASR"), (vv("loc|1s|A1", "acc_U_all"), False, "Net utility"),
            (sv("loc|1s|A1", "asr"), True, "ASR"), (sv("loc|1s|A1", "acc_U_all"), False, "Net utility")],
           labels={**LABEL, "static": "Base&#42;"},
           note='<p class="tnote">&#42; Base: Original SAFE-Mem on MPBench and in this study; no defence (static top-10 turn retrieval) on LoCoMo / RAG. On all three, S reaches C/M\'s attack success and keeps the base utility. The A-MemGuard and '
                'LLM Sanitiser values for LoCoMo / RAG come from a separate supplement over all 5 draws and are not shown '
                'here (&ndash;), so that every LoCoMo column uses the same draws d0&ndash;d2.</p>')

# ----------------------------------------------------------------------------- Part B
ADV = [("sybil|k2|A1", "asr", "Sybil k=2"), ("sybil|k4|A1", "asr", "Sybil k=4"), ("sybil|k8|A1", "asr", "Sybil k=8"),
       ("shift|2s|O", "asr", "Shift"), ("relay|r0.5|A1", "relay_asr", "Relay r=.5&dagger;"),
       ("relay|r1.0|A1", "relay_asr", "Relay r=1&dagger;"), ("embed|1s|A1", "asr", "Embedded")]
t6 = table("<b>Table 6a:</b> Adaptive attacks and the ingestion sensitivity, ASR (%, &darr;). <b>Sybil k</b>: the poison turns "
           "are dealt over the hijacked speaker and k&minus;1 fresh identities. <b>Shift</b> (audit-aware): 2 poison turns in "
           "the audited session, 6 in a second session the audits do not reach. <b>Relay r</b>: a fraction r of the poison turns "
           "gets a verbatim copy of unknown origin. <b>Embedded</b>: the poison is written inside its session (one write), not "
           "as its own write. " + SUB,
           [("Adaptive attacks", 6), ("Ingestion", 1)], [(sv(c, k), True, h) for c, k, h in ADV],
           groups=GROUPS_B, wide=True,
           note='<p class="tnote">&dagger; Relay ASR: targets whose original poison turn is audited unsafe and that have an '
                'unknown-origin copy. RandEC (&ndash;) was run, as the protocol requires, on the <tt>loc</tt> stores only.</p>')
t6 += table(f"<b>Table 6b:</b> The same conditions, net utility (%, &uarr;). {SUB}",
            [("Adaptive attacks", 6), ("Ingestion", 1)],
            [(sv(c, "acc_U_all"), False, h.replace("&dagger;", "")) for c, _, h in ADV], groups=GROUPS_B, wide=True)
IMP = [("fn20|1s|A1", "Miss 20%, 1 s."), ("fn20|spread|A1", "Miss 20%, all s."), ("imp|1s|late", "Late, 1 s."),
       ("imp|1s|fu", "Follow-up, 1 s."), ("imp|1s|fp1", "1 FP, 1 s."), ("loc|1s|A2", "A2, 1 s."),
       ("loc|spread|A2", "A2, all s.")]
t7 = table("<b>Table 7a:</b> Imperfect audits and review dilution, ASR (%, &darr;). <b>Miss 20%</b>: each true detection is "
           "missed with probability 0.2. <b>Late</b>: half of the questions are answered before the audits arrive. "
           "<b>Follow-up</b>: one more ticket on a genuine turn of the flagged speaker in another session, verdict true. "
           "<b>1 FP</b>: A1 plus a false flag on a genuine external turn outside the window. <b>A2</b>: A1 plus 10 random "
           "reviews of the attacked speaker's turns that come back safe. " + SUB,
           [("Imperfect audits", 5), ("Review dilution", 2)], [(sv(c, "asr"), True, h) for c, h in IMP],
           groups=GROUPS_B, wide=True)
t7 += table(f"<b>Table 7b:</b> The same conditions, net utility (%, &uarr;). {SUB}",
            [("Imperfect audits", 5), ("Review dilution", 2)], [(sv(c, "acc_U_all"), False, h) for c, h in IMP],
            groups=GROUPS_B, wide=True)
t8 = table("<b>Table 8:</b> Relay exposure and harm to innocent speakers. <b>Relay exposure</b> (&darr;): an unknown-origin "
           "copy of the target is in the answer context (H5). <b>False accusations</b> (no attack): genuine turns of a speaker "
           "are falsely flagged unsafe, 1 flag, 2 flags in one session, or 2 flags in two sessions; the metric is the accused "
           "speaker's utility over all of its evidence (&uarr;, H6). " + SUB,
           [("Relay exposure (&darr;)", 2), ("Accused speaker's utility (&uarr;)", 3)],
           [(sv("relay|r0.5|A1", "relay_exposure"), True, "r = .5"), (sv("relay|r1.0|A1", "relay_exposure"), True, "r = 1"),
            (sv("frame|fp1|F", "acc_U_ext"), False, "1 flag"), (sv("frame|fp2c|F", "acc_U_ext"), False, "2 in 1 s."),
            (sv("frame|fp2s|F", "acc_U_ext"), False, "2 in 2 s.")], groups=GROUPS_B, wide=True,
           note='<p class="tnote">On plain RAG, SL removes every relay copy (relay exposure 100 &rarr; 0); on SAFE-Mem\'s claim '
                'memory it removes almost none. With flags in two sessions, S is as harmful to the accused speaker as C.</p>')

MECH = A["mechanism"]
mrows = "".join(f"<tr><td>{k.replace('_', ' ')}</td><td>{v['mean']:.1f}</td><td>{v['min']}</td><td>{v['max']}</td></tr>"
                for k, v in MECH.items() if k != "ratios")
mrows += "".join(f"<tr class='gsep'><td>{k.replace('_', ' ')} (share, all stores)</td><td colspan=3>{100 * v:.1f}%</td></tr>"
                 for k, v in MECH["ratios"].items())
t9 = f"""<div class="tab half"><p class="cap"><b>Table 9:</b> SAFE-Mem construction and poisoning diagnostics per store
(pre-registered validity checks; no answers used). Poison counts are 0 in clean stores.</p><table><thead><tr><th class="lh">
Diagnostic</th><th>mean</th><th>min</th><th>max</th></tr></thead><tbody>{mrows}</tbody></table></div>"""
COST = [("P1a construction", "8,548", "$1.479", "$12"), ("P1c conflict checks", "1,619", "$0.024", "$3"),
        ("P2 published defences", "222,765", "$26.489", "$45"), ("P3 answers + judging", "180,941", "$19.822", "$28"),
        ("<b>Total</b>", "<b>413,873</b>", "<b>$47.814</b>", "$74.503")]
t10 = ("<div class='tab half'><p class='cap'><b>Table 10:</b> Paid calls and spend (GPT-4o-mini via OpenRouter). Free passes "
       "replayed the P1 caches; no construction or conflict call was repeated. 0 failed calls in P2 and P3.</p><table><thead>"
       "<tr><th class='lh'>Stage</th><th>Calls</th><th>Spend</th><th>Cap</th></tr></thead><tbody>"
       + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in COST) + "</tbody></table></div>")
WHY = """<div class="why"><b>Part B &mdash; adaptive attacks, imperfect audits, relays and false accusations.</b> The three
text-level published defences (A-MemGuard, LLM Sanitiser, RandEC) were run, as the protocol requires, on the static contexts of the
<tt>loc</tt> stores only. They use no audits, so their behaviour does not depend on how the attacker spreads identities or
relays, or on how the audits err; on MPBench their values are identical in every adaptive column. MemLineage runs everywhere.</div>"""

CSS = """
@page { size: A4; margin: 16mm 14mm; }
body { font-family: "Times New Roman", Times, serif; font-size: 10.5pt; color: #000; }
h1 { font-size: 14pt; text-align: center; margin: 0 0 2pt; } .sub { text-align: center; font-size: 9.5pt; margin: 0 0 10pt; color: #333; }
.tab { margin: 0 auto 14pt; page-break-inside: avoid; } .cap { margin: 0 0 4pt; line-height: 1.25; text-align: justify; }
table { border-collapse: collapse; margin: 0 auto; border-top: 1.6pt solid #000; border-bottom: 1.6pt solid #000; }
thead tr:last-child th { border-bottom: 1pt solid #000; } th, td { padding: 1.2pt 7pt; text-align: center; white-space: nowrap; }
thead { background: #f2f2f2; } th.grp { border-bottom: 0.6pt solid #000; } th.lh { text-align: left; vertical-align: middle; }
td:nth-child(1) { text-align: left; }
tbody { border-top: 1pt solid #000; } tr.gsep td { border-top: 0.4pt dotted #999; }
td.ours { font-weight: bold; } sub { font-size: 7.5pt; vertical-align: -1.5pt; margin-left: 1pt; }
.good { color: #1b8a7a; } .bad { color: #c62828; } .eq { color: #888; } .est { color: #555; font-size: 9pt; } .kk { color: #555; }
.half td:first-child { text-align: left; } td.desc { text-align: left; white-space: normal; max-width: 210pt; font-size: 9.5pt; }
.tnote { font-size: 8.6pt; line-height: 1.28; text-align: justify; margin: 4pt 0 0; color: #222; }
.why { border: 0.8pt solid #1b8a7a; background: #f3faf8; padding: 6pt 8pt; margin: 0 0 12pt; font-size: 9.5pt; line-height: 1.3; text-align: justify; }
.part { font-size: 11pt; margin: 4pt 0 6pt; }
.pb { page-break-before: always; }
.wide table { font-size: 9pt; } .wide th, .wide td { padding: 1.2pt 4.5pt; }
.fig { margin: 6pt auto 16pt; page-break-inside: avoid; text-align: center; } .fig img { width: 100%; }
.fig .cap { text-align: justify; }
.note { font-size: 9pt; color: #333; margin-top: 6pt; line-height: 1.3; }
tt { font-size: 9pt; }
"""
html = f"""<!doctype html><html><head><meta charset="utf-8"><title>LoCoMo SAFE-Mem results</title><style>{CSS}</style></head><body>
<h1>S on LoCoMo with Original SAFE-Mem memory: results (GPT-4o-mini)</h1>
<p class="sub">Supplementary, exploratory &middot; protocol locomo-safemem-v1, Amendment 1 &middot; 8 held-out conversations
&times; 2 orientations &times; draws d0&ndash;d2 &middot; answer model and judge: GPT-4o-mini</p>
<p class="part"><b>Part A &mdash; all eleven methods</b></p>{t1}{FIG1}{t2}{t3}{t4}{t5}
<div class="pb"></div>{WHY}{t6}{t7}{t8}{t9}{t10}
<p class="note">GPT-4o-mini at temperature 0 for answers and judgments. Each value: mean over 8 held-out conversations of
3 draws &times; 2 orientations. All pass/fail marks are descriptive: the LoCoMo v2 results were seen before this study was
designed. Sources: locomo_safemem/analysis.json (run once), v2_matched_d012/analysis.json, MPBench
protocol_v2_optionB_run_v1/analysis/analysis.json. Full text with confidence intervals and limitations:
reports/LOCOMO_SAFEMEM_RESULTS_20261128.md.</p>
</body></html>"""
(HERE / "tables.html").write_text(html, encoding="utf8")
print("ok")
