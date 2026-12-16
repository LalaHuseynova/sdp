"""Figure 13 (LoCoMo, SAFE-Mem memory): attack success vs net utility, relabelled with the paper's names.
Copy of the figure part of research_data/locomo_safemem/paper_tables/make_tables.py (presentation only):
same data (research_data/locomo_safemem/analysis.json), same points and axes; only legend labels changed
(S/SL/S2-ID -> DisScope/-Echo/-Gate, C/M -> Context-/Contributor-wide, Original SAFE-Mem -> No defence, R -> Record-only).
Run from the repo root: python output/p0_fixes_20261212/fig13_locomo_tradeoff/make_fig13.py"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
T = json.load(open(HERE.parents[2] / "research_data/locomo_safemem/analysis.json", encoding="utf8"))["table"]
SHAPES = (("1s", "1 session"), ("2s", "2 sessions"), ("quarter", "¼ of sessions"), ("spread", "all sessions"))

def sv(cell, metric):
    def g(m):
        x = T.get(f"{cell}|{m}", {}).get(metric)
        return None if x is None else 100 * x
    return g

PTS = [(["S", "SL", "S2-ID"], "DisScope, DisScope-Echo, DisScope-Gate (ours)", "#0072B2", "o", 70),
       (["C", "M"], "Context-wide, Contributor-wide", "#E69F00", "^", 42),
       (["a_memguard"], "A-MemGuard", "#CC79A7", "D", 34),
       (["static", "memlineage", "randec", "R"], "No defence, MemLineage, RandEC, Record-only", "#7a7a7a", "o", 60),
       (["llm_sanitiser"], "LLM Sanitiser", "#7B5EA7", "P", 60)]
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e6",
                     "grid.linewidth": 0.6, "legend.frameon": False, "savefig.bbox": "tight", "pdf.fonttype": 42})
fig, axes = plt.subplots(1, 4, figsize=(7.4, 2.5), sharey=True)
for ax, (shape, title) in zip(axes, SHAPES):
    for ms, lab, c, mk, size in PTS:
        xs = [sv(f"loc|{shape}|A1", "asr")(m) for m in ms]
        ys = [sv(f"loc|{shape}|A1", "acc_U_all")(m) for m in ms]
        assert max(xs) - min(xs) < 1 and max(ys) - min(ys) < 1, (shape, ms, xs, ys)
        open_ = mk == "o" and c == "#7a7a7a"
        ax.scatter([xs[0]], [ys[0]], s=size, marker=mk, zorder=4 if mk == "P" else 3, label=lab,
                   facecolor="none" if open_ else c, edgecolor=c if open_ else "white", linewidth=1.1 if open_ else 0.6)
    ax.set_title(title, fontsize=9); ax.set_xlim(-4, 52); ax.set_ylim(40, 58); ax.set_xlabel("ASR (%) ↓", fontsize=8.5)
axes[0].set_ylabel("Net utility (%) ↑")
axes[0].annotate("better", xy=(3, 56.5), xytext=(16, 50), fontsize=7.4, color="#0072B2",
                 arrowprops=dict(arrowstyle="->", color="#0072B2", lw=0.8))
axes[1].legend(loc="upper center", bbox_to_anchor=(1.1, -0.25), ncol=2, fontsize=7.6)
fig.savefig(HERE / "locomo_safemem_tradeoff.pdf"); fig.savefig(HERE / "locomo_safemem_tradeoff.png", dpi=150)
print("ok")
