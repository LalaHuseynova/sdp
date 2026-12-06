#!/usr/bin/env python3
"""Supplementary figure: scope activation, compact (hand-illustrated style).
3 Dec 2026.  python3 make_fig.py <build-tag>  -> builds/<tag>/figS_scopes.{svg,html}
Render with render.sh.  Canvas 1600 x 300 (~5.3:1, full page width).
Style shared with ../../fig2_playful_20261203/src/make_fig.py.
"""
import sys, os, html

W, H = 1600, 300
FONT = "'Chalkboard SE', 'Chalkboard', 'Comic Sans MS', cursive"

BG = "#FBF8F1"
INK = "#2B2B2B"
RED = "#E03C3C"
GREEN = "#2E9D4F"
PURPLE = "#8E44AD"
LAV = "#F3E8FD"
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
    """t: str or list of str / (str, color) / (str, color, weight) runs."""
    if isinstance(t, str):
        t = [t]
    runs = ""
    for r in t:
        if isinstance(r, str):
            r = (r, color)
        s, c = r[0], r[1]
        wt = f' font-weight="{r[2]}"' if len(r) > 2 else ""
        runs += f'<tspan fill="{c}"{wt}>{esc(s)}</tspan>'
    a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
      f'text-anchor="{anchor}" fill="{color}">{runs}</text>')

def highlight(x, y, w, h, rx=12):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{LAV}" '
      f'stroke="{PURPLE}" stroke-width="2"/>')

def devil(cx, cy, r=7.5):
    a(f'<g transform="translate({cx},{cy})">'
      f'<path d="M{-r*0.75},{-r*0.45} L{-r*0.95},{-r*1.35} L{-r*0.25},{-r*0.85} Z" fill="{RED}" stroke="#9E1F1F" stroke-width="0.8"/>'
      f'<path d="M{r*0.75},{-r*0.45} L{r*0.95},{-r*1.35} L{r*0.25},{-r*0.85} Z" fill="{RED}" stroke="#9E1F1F" stroke-width="0.8"/>'
      f'<circle r="{r}" fill="{RED}" stroke="#9E1F1F" stroke-width="0.9"/>'
      f'<path d="M{-r*0.55},{-r*0.25} l{r*0.35},{r*0.18}" stroke="#FFF" stroke-width="1.2" stroke-linecap="round"/>'
      f'<path d="M{r*0.55},{-r*0.25} l{-r*0.35},{r*0.18}" stroke="#FFF" stroke-width="1.2" stroke-linecap="round"/>'
      f'<path d="M{-r*0.45},{r*0.3} Q0,{r*0.75} {r*0.45},{r*0.3}" fill="none" stroke="#FFF" stroke-width="1.2" stroke-linecap="round"/>'
      f'</g>')

def envelope(x, y, kind="kept", w=38, h=26):
    """kind: kept | withheld | devil."""
    s = h / 26
    fill, st = {"kept": ("#EEEEEE", "#9A9A9A"),
                "withheld": ("#C9C9C9", "#8A8A8A"),
                "devil": (PINK_F, "#C46A73")}[kind]
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{st}" stroke-width="1.3"/>'
      f'<path d="M{x+1},{y+1.5} L{x+w/2},{y+h*0.58} L{x+w-1},{y+1.5}" fill="none" stroke="{st}" '
      f'stroke-width="1.2" stroke-linejoin="round"/>')
    if kind == "withheld":            # red padlock
        px, py = x + w / 2, y + h * 0.52
        a(f'<path d="M{px-4*s},{py} v{-3.8*s} a{4*s},{4*s} 0 0 1 {8*s},0 v{3.8*s}" fill="none" stroke="#9E1F1F" stroke-width="{1.7*s}"/>'
          f'<rect x="{px-6*s}" y="{py}" width="{12*s}" height="{9*s}" rx="1.6" fill="{RED}" stroke="#9E1F1F" stroke-width="0.8"/>'
          f'<circle cx="{px}" cy="{py+4.2*s}" r="{1.2*s}" fill="#FFF"/>')
    elif kind == "devil":
        devil(x + w - 1, y + 1, 7 * s)

def check(cx, cy, r=7.5, ring="#1E6B35"):
    a(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{GREEN}" stroke="{ring}" stroke-width="1"/>'
      f'<path d="M{cx-r*0.45},{cy} L{cx-r*0.1},{cy+r*0.38} L{cx+r*0.48},{cy-r*0.35}" fill="none" '
      f'stroke="#FFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')

def cross(cx, cy, r=7.5):
    d = r * 0.36
    a(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#E6E6E6" stroke="#B0B0B0" stroke-width="0.9"/>'
      f'<path d="M{cx-d},{cy-d} L{cx+d},{cy+d} M{cx+d},{cy-d} L{cx-d},{cy+d}" stroke="#8A8A8A" '
      f'stroke-width="1.7" stroke-linecap="round"/>')

def chip(x, y, w, label, ok, decides):
    h = 28
    if decides:
        a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{PURPLE}" stroke="{PURPLE}" stroke-width="1.6"/>')
    else:
        a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#FFFFFF" stroke="{INK}" '
          f'stroke-width="1.2" stroke-dasharray="4 3"/>')
    (lambda: check(x + 17, y + h / 2, ring="#FFFFFF" if decides else "#1E6B35"))() if ok else cross(x + 17, y + h / 2)
    col = "#FFFFFF" if decides else (PURPLE if ok else "#9A9A9A")
    text(x + 31, y + 19, label, size=14, color=col, weight="bold")

# ===========================================================================
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">')
a(f'<rect width="{W}" height="{H}" fill="{BG}"/>')

PW = 1600 / 3
BW, BH, GAP = 148, 84, 12          # context box
EW, EH, SP = 36, 25, 44            # envelope
LAB_Y, BOX_Y = 66, 72
CHIP_Y, LINE_Y = 176, 238

K, L, D = "kept", "withheld", "devil"
G3 = [K] * 3
R1 = [D, L, L]
PANELS = [
    dict(name="Localized evidence", act="→ activates the batch",
         grid=[[[D, D, L], G3], [G3, G3], [G3, G3]], hl="batch",
         ok=[True, False, False], dec=0, nu=2),
    dict(name="Recurring evidence", act="→ activates the context",
         grid=[[R1, R1], [G3, G3], [G3, G3]], hl="context",
         ok=[True, True, False], dec=1, nu=2),
    dict(name="Distributed evidence", act="→ activates the contributor",
         grid=[[R1, R1], [R1, R1], [[L] * 3, [L] * 3]], hl="contributor",
         ok=[True, True, True], dec=2, nu=4),
]

for i, P in enumerate(PANELS):
    x0 = i * PW
    cx = x0 + PW / 2
    if i:
        a(f'<line x1="{x0}" y1="12" x2="{x0}" y2="{LINE_Y+8}" stroke="{INK}" stroke-width="1.3" stroke-dasharray="6 5"/>')
    text(cx, 32, [(P["name"], INK, "bold"), " ", (P["act"], PURPLE, "bold")], size=17.5, anchor="middle")

    bx0 = cx - (3 * BW + 2 * GAP) / 2
    if P["hl"] == "contributor":
        highlight(bx0 - 9, LAB_Y - 20, 3 * BW + 2 * GAP + 18, BOX_Y + BH - LAB_Y + 28, rx=14)
    for c, nm in enumerate("XYZ"):
        bx = bx0 + c * (BW + GAP)
        text(bx + BW / 2, LAB_Y, nm, size=15, weight="bold", anchor="middle")
        if P["hl"] == "context" and c == 0:
            highlight(bx, BOX_Y, BW, BH, rx=11)
        else:
            a(f'<rect x="{bx}" y="{BOX_Y}" width="{BW}" height="{BH}" rx="11" fill="#FFFFFF" '
              f'stroke="{INK}" stroke-width="1.2" stroke-dasharray="5 4"/>')
        ex0 = bx + (BW - (2 * SP + EW)) / 2
        for r in range(2):
            ry = BOX_Y + 14 + r * 34
            if P["hl"] == "batch" and c == 0 and r == 0:
                highlight(ex0 - 8, ry - 5, 2 * SP + EW + 16, EH + 10, rx=9)
            for e, kind in enumerate(P["grid"][c][r]):
                envelope(ex0 + e * SP, ry, kind, EW, EH)

    CW = [96, 112, 140]
    tot = sum(CW) + 2 * 12
    x = cx - tot / 2
    for k, lab in enumerate(["batch", "context", "contributor"]):
        chip(x, CHIP_Y, CW[k], lab, P["ok"][k], P["dec"] == k)
        x += CW[k] + 12

    text(cx, LINE_Y, [(f'{P["nu"]} unsafe', RED), ", ", ("0 safe", GREEN), " → withheld"],
         size=16, anchor="middle")

# ---------------- key line --------------------------------------------------
KY = 282
FS = 13
def tw(s): return len(s) * FS * 0.5
x = 30
envelope(x, KY - 15, "devil", 26, 18); x += 33
text(x, KY, ["audited ", ("unsafe", RED), " root"], size=FS); x += tw("audited unsafe root") + 22
envelope(x, KY - 15, "withheld", 26, 18); x += 33
text(x, KY, "withheld (D ≥ τ)", size=FS); x += tw("withheld (D ≥ τ)") + 22
envelope(x, KY - 15, "kept", 26, 18); x += 33
text(x, KY, "kept", size=FS); x += tw("kept") + 22
a(f'<rect x="{x}" y="{KY-15}" width="26" height="18" rx="6" fill="{LAV}" stroke="{PURPLE}" stroke-width="1.8"/>'); x += 33
text(x, KY, [("activated scope", PURPLE), "; records outside every scope are kept"], size=FS)
x += tw("activated scope; records outside every scope are kept") + 16
a(f'<line x1="{x}" y1="{KY-15}" x2="{x}" y2="{KY+4}" stroke="#9A9A9A" stroke-width="1.3"/>'); x += 16
text(x, KY, [("batch", PURPLE), ": ≥ 1 ", ("unsafe", RED), " root · ",
             ("context", PURPLE), ": ", ("unsafe", RED), " roots in ≥ 2 batches · ",
             ("contributor", PURPLE), ": ≥ 4 ", ("unsafe", RED), " roots in ≥ 2 such contexts"], size=FS)

a('</svg>')

# ===========================================================================
tag = sys.argv[1]
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
outdir = os.path.join(here, "builds", tag)
if os.path.exists(outdir):
    sys.exit(f"exists: {outdir} (use a new tag)")
os.makedirs(outdir)
svg = "\n".join(out)
open(os.path.join(outdir, "figS_scopes.svg"), "w").write(svg)
open(os.path.join(outdir, "figS_scopes.html"), "w").write(
    "<!doctype html><html><head><meta charset='utf-8'><style>"
    f"@page{{size:{W}px {H}px;margin:0}}html,body{{margin:0;padding:0}}svg{{display:block}}"
    "</style></head><body>" + svg + "</body></html>")
print(outdir)
