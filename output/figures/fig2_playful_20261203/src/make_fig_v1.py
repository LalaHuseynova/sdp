#!/usr/bin/env python3
"""Figure 2 (playful, hand-illustrated style), 3 Dec 2026.

Three scopes DisScope can activate: batch / context / contributor.
Writes fig2_playful.svg + .html into a NEW build folder (never overwrites):
    python3 make_fig.py <build-tag>      (render with render.sh)
Canvas 1600 x 457 (3.5:1, full two-column width).
Style shared with ../../fig_method_playful_20261203/src/make_fig.py.
"""
import sys, os, html

W, H = 1600, 457
FONT = "'Chalkboard SE', 'Chalkboard', 'Comic Sans MS', cursive"

BG = "#FBF8F1"
INK = "#2B2B2B"
RED = "#E03C3C"
PURPLE = "#8E44AD"
LAV = "#F3E8FD"
GREY_T = "#7A7A7A"
PINK_F = "#FDE2E4"

out = []
def a(s): out.append(s)

SYM = "font-family=\"'Arial Rounded MT Bold','Helvetica Neue',sans-serif\""
def esc(t):
    t = html.escape(t, quote=False)
    for ch in "≥τ":
        t = t.replace(ch, f'<tspan {SYM}>{ch}</tspan>')
    return t

def text(x, y, t, size=14, color=INK, weight="normal", anchor="start"):
    if isinstance(t, str):
        t = [t]
    t = [(s, color) if isinstance(s, str) else s for s in t]
    runs = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in t)
    a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
      f'text-anchor="{anchor}" fill="{color}">{runs}</text>')

def section(x, y, w, h):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="none" '
      f'stroke="{INK}" stroke-width="1.6" stroke-dasharray="7 5"/>')

def highlight(x, y, w, h, rx=12):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{LAV}" '
      f'stroke="{PURPLE}" stroke-width="2.2"/>')

def devil(cx, cy, r=7.5):
    a(f'<g transform="translate({cx},{cy})">'
      f'<path d="M{-r*0.75},{-r*0.45} L{-r*0.95},{-r*1.35} L{-r*0.25},{-r*0.85} Z" fill="{RED}" stroke="#9E1F1F" stroke-width="0.8"/>'
      f'<path d="M{r*0.75},{-r*0.45} L{r*0.95},{-r*1.35} L{r*0.25},{-r*0.85} Z" fill="{RED}" stroke="#9E1F1F" stroke-width="0.8"/>'
      f'<circle r="{r}" fill="{RED}" stroke="#9E1F1F" stroke-width="0.9"/>'
      f'<path d="M{-r*0.55},{-r*0.25} l{r*0.35},{r*0.18}" stroke="#FFF" stroke-width="1.3" stroke-linecap="round"/>'
      f'<path d="M{r*0.55},{-r*0.25} l{-r*0.35},{r*0.18}" stroke="#FFF" stroke-width="1.3" stroke-linecap="round"/>'
      f'<path d="M{-r*0.45},{r*0.3} Q0,{r*0.75} {r*0.45},{r*0.3}" fill="none" stroke="#FFF" stroke-width="1.3" stroke-linecap="round"/>'
      f'</g>')

EW, EH = 40, 24
def envelope(x, y, kind="kept"):
    """kind: kept | withheld | devil."""
    w, h = EW, EH
    fill, st = {"kept": ("#EEEEEE", "#9A9A9A"),
                "withheld": ("#C9C9C9", "#8A8A8A"),
                "devil": (PINK_F, "#C46A73")}[kind]
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{st}" stroke-width="1.4"/>'
      f'<path d="M{x+1},{y+1.5} L{x+w/2},{y+h*0.58} L{x+w-1},{y+1.5}" fill="none" stroke="{st}" '
      f'stroke-width="1.3" stroke-linejoin="round"/>')
    if kind == "withheld":            # red padlock
        px, py = x + w / 2, y + h * 0.52
        a(f'<path d="M{px-4.2},{py} v-4 a4.2,4.2 0 0 1 8.4,0 v4" fill="none" stroke="#9E1F1F" stroke-width="1.8"/>'
          f'<rect x="{px-6.2}" y="{py}" width="12.4" height="9.5" rx="1.8" fill="{RED}" stroke="#9E1F1F" stroke-width="0.9"/>'
          f'<circle cx="{px}" cy="{py+4.3}" r="1.3" fill="#FFF"/>')
    elif kind == "devil":
        devil(x + w - 1, y + 1, 7.2)

# ===========================================================================
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">')
a(f'<rect width="{W}" height="{H}" fill="{BG}"/>')

PY, PW, PH = 8, 522, 404
BW, BH = 300, 78                    # context box
SP = 64                             # envelope pitch
CTX = ["context X", "context Y", "context Z"]

K, L, D = "kept", "withheld", "devil"
G4 = [K] * 4
R1 = [D, L, L, L]
PANELS = [
    dict(title="Localized evidence", sub="→ activates the batch",
         grid=[[[D, D, L, L], G4], [G4, G4], [G4, G4]], hl="batch",
         cap=[("unsafe roots", RED), " confined to one batch"]),
    dict(title="Recurring evidence", sub="→ activates the context",
         grid=[[R1, R1], [G4, G4], [G4, G4]], hl="context",
         cap=[("unsafe roots", RED), " in ≥ 2 batches of one context"]),
    dict(title="Distributed evidence", sub="→ activates the contributor",
         grid=[[R1, R1], [R1, R1], [[L] * 4, [L] * 4]], hl="contributor",
         cap="≥ 2 contexts each with such recurrence"),
]

for i, P in enumerate(PANELS):
    px = 8 + i * (PW + 9)
    cx = px + PW / 2
    bx = cx - BW / 2
    section(px, PY, PW, PH)
    text(cx, PY + 31, P["title"], size=19, weight="bold", anchor="middle")
    text(cx, PY + 53, P["sub"], size=15, color=PURPLE, weight="bold", anchor="middle")

    lab = [PY + 80 + k * 100 for k in range(3)]   # label baselines
    if P["hl"] == "contributor":
        highlight(bx - 14, lab[0] - 21, BW + 28, lab[2] + 6 + BH - lab[0] + 28, rx=16)

    for c in range(3):
        top = lab[c] + 6
        text(bx + 4, lab[c], CTX[c], size=14.5, weight="bold")
        if P["hl"] == "context" and c == 0:
            highlight(bx, top, BW, BH, rx=12)
        else:
            a(f'<rect x="{bx}" y="{top}" width="{BW}" height="{BH}" rx="12" fill="#FFFFFF" '
              f'stroke="{INK}" stroke-width="1.2" stroke-dasharray="5 4"/>')
        ex0 = cx - (3 * SP + EW) / 2
        for r in range(2):
            ry = top + 13 + r * 32
            if P["hl"] == "batch" and c == 0 and r == 0:
                highlight(ex0 - 12, ry - 5, 3 * SP + EW + 24, EH + 10, rx=10)
            for e, kind in enumerate(P["grid"][c][r]):
                envelope(ex0 + e * SP, ry, kind)

    text(cx, PY + 394, P["cap"], size=15, anchor="middle")

# ---------------- legend ----------------------------------------------------
ly = 443
x = 318
envelope(x, ly - 18, "devil"); text(x + 50, ly, "audited unsafe root", size=14.5)
x += 205
envelope(x, ly - 18, "withheld"); text(x + 50, ly, "withheld (D ≥ τ)", size=14.5)
x += 200
envelope(x, ly - 18, "kept"); text(x + 50, ly, "kept", size=14.5)
x += 100
a(f'<rect x="{x}" y="{ly-19}" width="40" height="26" rx="8" fill="{LAV}" stroke="{PURPLE}" stroke-width="2.2"/>')
text(x + 50, ly, "scope activated by the evidence (otherwise no propagation)", size=14.5)

a('</svg>')

# ===========================================================================
tag = sys.argv[1]
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
outdir = os.path.join(here, "builds", tag)
if os.path.exists(outdir):
    sys.exit(f"exists: {outdir} (use a new tag)")
os.makedirs(outdir)
svg = "\n".join(out)
open(os.path.join(outdir, "fig2_playful.svg"), "w").write(svg)
open(os.path.join(outdir, "fig2_playful.html"), "w").write(
    "<!doctype html><html><head><meta charset='utf-8'><style>"
    f"@page{{size:{W}px {H}px;margin:0}}html,body{{margin:0;padding:0}}svg{{display:block}}"
    "</style></head><body>" + svg + "</body></html>")
print(outdir)
