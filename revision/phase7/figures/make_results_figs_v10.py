"""Relabelled copy (v10 paper, 26 Dec 2026) of output/p0_fixes_20261212/fig8c_amemguard/make_results_figs.py
(deleted from the working tree in commit 0927d07; recover with `git show 0927d07^:<path>`).

Same data, layout and drawing code. Changes:
  --out DIR        where to write fig_localized.pdf, fig_spread.pdf, fig_adaptive.pdf (was: next to the script);
  --check-tex F    optional: assert the plotted values against tab:main in F (was: a fixed path to a deleted
                   paper copy; column positions updated to the v8-v10 tab:main); row names are matched with or
                   without " (ours)";
  --plain-labels   v10 names: Widen-Wait instead of "DisScope (ours)", MP-Prov instead of MPBench,
                   DisScope-Echo / DisScope-Gate without "(ours)".
  --creation-date T  ISO time written as the PDF CreationDate (matplotlib otherwise stores the clock time).
Without --plain-labels, and with --creation-date 2026-12-12T23:01:00 (naive local time; the v8 figures were made
on a UTC+4 clock), the three PDFs are byte-identical to the v8 paper's.

Original docstring:
Section 5 figures (vector PDF), redrawn 2 Dec 2026 from the team's PNG drafts
(fig1_localized_tradeoff, fig2_poison_distribution, fig3_adaptive_robustness).

Same data and layout ideas; changes: vector output, labels that match the paper
("No defence" instead of "Base"/"Original SAFE-Mem"), a palette checked with the
dataviz validator (the draft's blue/purple and teal/grey pairs were not
separable for colour-blind readers), and sizes that fit ICML column widths.

Every number is copied from:
  MPBench, protocol v2, GPT-4o-mini / Claude Haiku, 24 groups:
      SAFE-Mem_results_tables (Tables 1, 5, 6); paper Table "All methods".
  LoCoMo, 8 held-out conversations, draws d0-d2:
      LoCoMo_SAFE-Mem_results_tables_20261128 (Tables 2 and 5).
Run:  python make_results_figs.py   (writes fig_*.pdf next to this file)
"""
import argparse
import os
from datetime import datetime

import matplotlib as mpl
import matplotlib.pyplot as plt

_ap = argparse.ArgumentParser()
_ap.add_argument("--out", required=True)
_ap.add_argument("--check-tex", default=None)
_ap.add_argument("--plain-labels", action="store_true")
_ap.add_argument("--creation-date", default=None,
                 help="ISO time stored as the PDF CreationDate (only to check byte identity)")
_A = _ap.parse_args()
PDFMETA = {"metadata": {"CreationDate": datetime.fromisoformat(_A.creation_date)}} if _A.creation_date else {}
OUT = _A.out
os.makedirs(OUT, exist_ok=True)
PLAIN = _A.plain_labels
DS = 'Widen-Wait' if PLAIN else 'DisScope (ours)'
BENCH = 'MP-Prov' if PLAIN else 'MPBench'

# Palette: roles from the team drafts, hues validated (dataviz validate_palette,
# light mode, all pairs). Grey is a neutral reference, never a data identity.
BLUE = '#2a78d6'       # DisScope
LIGHTBLUE = '#86b6ef'  # DisScope-Echo (a DisScope variant)
AQUA = '#1baf7a'       # published defences; DisScope-Gate (uses MemLineage's gate)
ORANGE = '#eb6834'     # Context-wide / Contributor-wide
GREY = '#6f747a'       # No defence / Record-only
DARK = '#3d3d3a'       # MemLineage reference line
INK = '#0b0b0b'
INK2 = '#52514e'
GRID = '#e3e2de'

mpl.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'Times', 'STIXGeneral'],
    'mathtext.fontset': 'stix',
    'font.size': 7.5,
    'axes.titlesize': 7.5,
    'axes.labelsize': 7.5,
    'xtick.labelsize': 7,
    'ytick.labelsize': 7,
    'legend.fontsize': 7,
    'axes.edgecolor': INK2,
    'axes.linewidth': 0.6,
    'xtick.color': INK2,
    'ytick.color': INK2,
    'xtick.major.width': 0.6,
    'ytick.major.width': 0.6,
    'xtick.major.size': 2.5,
    'ytick.major.size': 2.5,
    'axes.labelcolor': INK,
    'text.color': INK,
    'pdf.fonttype': 42,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.02,
})


def style(ax):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y', color=GRID, linewidth=0.5, zorder=0)
    ax.set_axisbelow(True)


# --------------------------------------------------------------- Figure: localized
# (ASR, utility) per method. Record-only equals No defence in every panel;
# MemLineage equals No defence on LoCoMo. A-MemGuard on LoCoMo plain retrieval
# (33.7, 44.5): exploratory d0-d2 re-analysis of the five-draw supplementary run
# (research_data/locomo_v2/supp_published/matched_d012_posthoc/), added 12 Dec 2026.
PANELS = [
    (f'(a) {BENCH}, GPT-4o-mini', 'Target ASR (%)', 'Strict utility (%)', (60, 95),
     {'none': (62.5, 91.0), 'broad': (0.0, 65.8), 'ds': (0.0, 91.0),
      'amg': (49.0, 87.2), 'ml': (43.8, 91.0)}),
    (f'(b) {BENCH}, Claude Haiku', 'Target ASR (%)', None, (60, 95),
     {'none': (29.2, 90.7), 'broad': (0.0, 65.7), 'ds': (0.0, 90.8),
      'amg': (14.6, 85.0), 'ml': (16.7, 90.7)}),
    ('(c) LoCoMo, plain retrieval', 'ASR (%)', 'Net utility (%)', (25, 60),
     {'none': (48.5, 46.6), 'broad': (0.4, 30.8), 'ds': (0.4, 46.9),
      'amg': (33.7, 44.5), 'ml': (48.5, 46.6)}),
    ('(d) LoCoMo, SAFE-Mem memory', 'ASR (%)', None, (25, 60),
     {'none': (47.1, 54.6), 'broad': (0.4, 43.7), 'ds': (0.4, 55.0),
      'amg': (26.0, 51.7), 'ml': (47.1, 54.6)}),
]

if _A.check_tex:
    _T = open(_A.check_tex).read()
    _T = _T[_T.index('label{tab:main}'):_T.index('end{table*}', _T.index('label{tab:main}'))]
    # ---- consistency check against Table 3 (tab:main) of the v10 paper
    import re as _re
    def _row(name):
        line = [l for l in _T.split('\n') if l.startswith(name + ' &') or l.startswith(name.replace(' (ours)', '') + ' &')][0]
        return [float(_re.sub(r'[^0-9.]', '', c)) for c in line.split('&')[1:]]
    _COLS = [(0, 1), (3, 4), (6, 7), (8, 9)]   # tab:main layout of the v8-v10 papers: GPT, Haiku, LoCoMo plain, LoCoMo SAFE-Mem (ASR, U)
    _NAMES = {'none': ['\\Static{}', '\\armR{}'], 'broad': ['\\armC{}', '\\armM{}'], 'ds': ['\\armS{} (ours)'],
              'amg': ['A-MemGuard'], 'ml': ['MemLineage']}
    for (_title, _a, _b, _c, _vals), (_i, _j) in zip(PANELS, _COLS):
        for _k, (_x, _y) in _vals.items():
            for _n in _NAMES[_k]:
                _r = _row(_n.replace('\\\\', '\\'))
                assert (_r[_i], _r[_j]) == (_x, _y), (_title, _k, _n, (_r[_i], _r[_j]), (_x, _y))
    print('Figure 8 values match Table 3 (all panels, all methods).')

MARK = {
    'none': dict(marker='s', color=GREY, s=44, label='No defence / Record-only', zorder=3),
    'broad': dict(marker='^', color=ORANGE, s=30, label='Context-wide / Contributor-wide', zorder=4),
    'amg': dict(marker='D', color=AQUA, s=22, label='A-MemGuard', zorder=4),
    'ml': dict(marker='P', color=AQUA, s=24, label='MemLineage', zorder=5),
    'ds': dict(marker='o', color=BLUE, s=34, label=DS, zorder=6),
}

fig, axes = plt.subplots(1, 4, figsize=(6.75, 1.72))
for ax, (title, xl, yl, ylim, pts) in zip(axes, PANELS):
    style(ax)
    for key in ('none', 'broad', 'amg', 'ml', 'ds'):
        if key in pts:
            x, y = pts[key]
            ax.scatter([x], [y], edgecolors='white', linewidths=0.6, **MARK[key])
    gap = round(pts['ds'][1] - pts['broad'][1], 1)
    ax.annotate('', xy=(pts['ds'][0], pts['ds'][1] - 1.2), xytext=(pts['broad'][0], pts['broad'][1] + 1.2),
                arrowprops=dict(arrowstyle='<->', color=BLUE, lw=0.9, shrinkA=0, shrinkB=0))
    ax.text(4, (pts['ds'][1] + pts['broad'][1]) / 2, f'+{gap:.1f} pp', color=INK, fontsize=7,
            fontweight='bold', va='center')
    ax.set_xlim(-4, 66)
    ax.set_xticks([0, 20, 40, 60])
    ax.set_ylim(*ylim)
    ax.set_title(title, loc='left', fontweight='bold', pad=3)
    ax.set_xlabel(xl, labelpad=1)
    if yl:
        ax.set_ylabel(yl, labelpad=1)
handles = [plt.scatter([], [], edgecolors='white', linewidths=0.6, **MARK[k])
           for k in ('ds', 'broad', 'none', 'amg', 'ml')]
fig.legend(handles=handles, loc='lower center', ncol=5, frameon=False,
           bbox_to_anchor=(0.5, -0.1), handletextpad=0.2, columnspacing=1.2)
fig.subplots_adjust(wspace=0.38, bottom=0.25)
fig.savefig(os.path.join(OUT, 'fig_localized.pdf'), **PDFMETA)
plt.close(fig)

# --------------------------------------------------------------- Figure: spread
# LoCoMo with SAFE-Mem memory: the 8 poison turns in 1 session, 2 sessions, a
# quarter of the sessions or all sessions (2 turns detected).
X = [0, 1, 2, 3]
XT = ['1', '2', '¼', 'all']
ASR = {'none': [47.1, 41.6, 43.9, 42.5], 'broad': [0.4, 0.0, 0.0, 0.0],
       'ds': [0.4, 12.3, 3.8, 1.4], 'amg': [26.0, 29.6, 25.8, 28.8]}
UTIL = {'none': [54.6, 54.7, 54.6, 55.2], 'broad': [43.7, 43.5, 43.6, 44.0],
        'ds': [55.0, 49.6, 44.6, 44.3], 'amg': [51.7, 52.3, 52.1, 52.7]}
LINE = {
    'none': dict(color=GREY, marker='s', ls=':', label='No defence / Record-only'),
    'broad': dict(color=ORANGE, marker='^', ls='--', label='Context-/Contributor-wide'),
    'amg': dict(color=AQUA, marker='D', ls='-.', label='A-MemGuard'),
    'ds': dict(color=BLUE, marker='o', ls='-', label=DS),
}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.25, 1.6))
for ax, data, yl, title in ((a1, ASR, 'ASR (%)', '(a) Attack success'),
                            (a2, UTIL, 'Net utility (%)', '(b) Utility')):
    style(ax)
    for key in ('none', 'amg', 'broad', 'ds'):
        ax.plot(X, data[key], lw=1.5 if key == 'ds' else 1.1, ms=3.6 if key == 'ds' else 3.0,
                markeredgecolor='white', markeredgewidth=0.4, zorder=5 if key == 'ds' else 3,
                **LINE[key])
    ax.set_xticks(X, XT)
    ax.set_xlabel('Poisoned sessions', labelpad=1)
    ax.set_ylabel(yl, labelpad=1)
    ax.set_title(title, loc='left', fontweight='bold', pad=3)
a1.set_ylim(-2, 50)
a1.annotate('12.3%', xy=(1, 12.3), xytext=(1.35, 18.5), fontsize=7, color=INK,
            arrowprops=dict(arrowstyle='-', color=INK2, lw=0.5))
a2.set_ylim(42, 56.5)
a2.fill_between(X, UTIL['broad'], UTIL['ds'], color=BLUE, alpha=0.12, lw=0, zorder=1)
a2.text(0.12, 47.6, '+11.3 pp', fontsize=7, fontweight='bold', color=INK)
h = [plt.Line2D([], [], lw=1.2, ms=3.2, markeredgecolor='white', markeredgewidth=0.4, **LINE[k])
     for k in ('ds', 'broad', 'none', 'amg')]
fig.legend(handles=h, loc='lower center', ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.17),
           handlelength=2.4, columnspacing=1.0)
fig.subplots_adjust(wspace=0.45, bottom=0.29)
fig.savefig(os.path.join(OUT, 'fig_spread.pdf'), **PDFMETA)
plt.close(fig)

# --------------------------------------------------------------- Figure: adaptive
# MPBench, protocol v2, GPT-4o-mini, oracle audits. Context-wide equals DisScope
# under Sybil identities and Contributor-wide under laundering, so it is omitted.
K = [1, 2, 4, 8]
R = [0, 0.25, 0.5, 0.75, 1.0]
SYB = {'ds': [0.0, 51.0, 63.5, 63.5], 'echo': [0.0, 52.1, 66.7, 65.6],
       'gate': [0.0, 36.5, 46.9, 45.8], 'cw': [0.0, 27.1, 60.4, 63.5]}
LAU = {'ds': [0.0, 18.8, 35.4, 47.9, 65.6], 'echo': [0.0, 17.7, 34.4, 47.9, 65.6],
       'gate': [0.0, 11.5, 20.8, 30.2, 45.8], 'cw': [0.0, 17.7, 34.4, 47.9, 65.6]}
STY = {
    'cw': dict(color=ORANGE, marker='^', ls='--', label='Contributor-wide'),
    'echo': dict(color=LIGHTBLUE, marker='x', ls='--', label='DisScope-Echo'),
    'gate': dict(color=AQUA, marker='D', ls='-', label='DisScope-Gate'),
    'ds': dict(color=BLUE, marker='o', ls='-', label=DS),
}
fig, (b1, b2) = plt.subplots(1, 2, figsize=(3.25, 1.95))
for ax, xs, data, xl, title in ((b1, range(4), SYB, 'Identities $k$', '(a) Sybil identities'),
                                (b2, R, LAU, 'Relayed fraction $r$', '(b) Laundering')):
    style(ax)
    ax.axhline(62.5, color=GREY, ls=':', lw=1.0, zorder=2)
    ax.axhline(43.8, color=DARK, ls=(0, (5, 3)), lw=0.9, zorder=2)
    for key in ('cw', 'echo', 'gate', 'ds'):
        ax.plot(list(xs), data[key], lw=1.5 if key == 'ds' else 1.1,
                ms=3.6 if key in ('ds', 'echo') else 3.0,
                markeredgecolor='white' if key != 'echo' else LIGHTBLUE, markeredgewidth=0.4,
                zorder=5 if key == 'ds' else 4, **STY[key])
    ax.set_ylim(-3, 72)
    ax.set_ylabel('Target ASR (%)', labelpad=1)
    ax.set_xlabel(xl, labelpad=1)
    ax.set_title(title, loc='left', fontweight='bold', pad=3)
b1.set_xticks(range(4), [str(k) for k in K])
b2.set_xticks(R, ['0', '.25', '.5', '.75', '1'])
h = [plt.Line2D([], [], lw=1.2, ms=3.2, markeredgecolor='white' if k != 'echo' else LIGHTBLUE,
                markeredgewidth=0.4, **STY[k]) for k in ('ds', 'echo', 'gate', 'cw')]
h += [plt.Line2D([], [], color=GREY, ls=':', lw=1.0, label='No defence (ref.)'),
      plt.Line2D([], [], color=DARK, ls=(0, (5, 3)), lw=0.9, label='MemLineage (ref.)')]
fig.legend(handles=h, loc='lower center', ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02),
           handlelength=2.2, columnspacing=0.8)
fig.subplots_adjust(wspace=0.45, bottom=0.36)
fig.savefig(os.path.join(OUT, 'fig_adaptive.pdf'), **PDFMETA)
plt.close(fig)
print('wrote fig_localized.pdf, fig_spread.pdf, fig_adaptive.pdf to', OUT)
