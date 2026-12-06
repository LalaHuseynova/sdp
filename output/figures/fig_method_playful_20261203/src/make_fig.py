#!/usr/bin/env python3
"""Method figure (playful, hand-illustrated style), 3 Dec 2026.

DisScope: which scope an audited unsafe root activates (batch / context /
contributor), and what happens inside an activated scope.

Writes fig_method_playful.svg + .html into a NEW build folder (never
overwrites):  python3 make_fig.py <build-tag>.  Render with render.sh.
Canvas 1600 x 460 (about 3.5:1, full two-column width).
Style shared with ../../fig1_playful_20261202/src/make_fig.py.
"""
import sys, os, html

W, H = 1600, 460
FONT = "'Chalkboard SE', 'Chalkboard', 'Comic Sans MS', cursive"

BG = "#FBF8F1"
INK = "#2B2B2B"
ARROW = "#7EC8F0"
GREEN = "#2E9D4F"
RED = "#E03C3C"
PURPLE = "#8E44AD"
LAV = "#F3E8FD"
GREY = "#8A8A8A"
GREY_T = "#7A7A7A"        # grey text ("kept")
PINK_F = "#FDE2E4"
YEL = "#FFD54F"

out = []
def a(s): out.append(s)
SYM = "font-family=\"'Arial Rounded MT Bold','Helvetica Neue',sans-serif\""
def esc(t):
    t = html.escape(t, quote=False)
    for ch in "≥τ":
        t = t.replace(ch, f'<tspan {SYM}>{ch}</tspan>')
    return t

def text(x, y, t, size=13.5, color=INK, weight="normal", anchor="start"):
    """t: str, or list of str / (str, color) runs."""
    if isinstance(t, str):
        t = [t]
    t = [(s, color) if isinstance(s, str) else s for s in t]
    runs = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in t)
    a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
      f'text-anchor="{anchor}" fill="{color}">{runs}</text>')

def section(x, y, w, h):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="none" '
      f'stroke="{INK}" stroke-width="1.6" stroke-dasharray="7 5"/>')

def header(x, y, n, runs, size=17):
    a(f'<circle cx="{x+11}" cy="{y-5.5}" r="11.5" fill="#FFFFFF" stroke="{INK}" stroke-width="1.6"/>')
    text(x + 11, y - 0.5, str(n), size=13.5, weight="bold", anchor="middle")
    text(x + 30, y, runs, size=size, weight="bold")

def highlight(x, y, w, h, rx=12):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{LAV}" '
      f'stroke="{PURPLE}" stroke-width="1.9" stroke-dasharray="6 4"/>')

def arrow(d, color=ARROW, width=2.6, marker="arrowBlue"):
    a(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
      f'stroke-linecap="round" marker-end="url(#{marker})"/>')

# ---------- badges / tokens ----------------------------------------------
def devil(cx, cy, r=7.5):
    a(f'<g transform="translate({cx},{cy})">'
      f'<path d="M{-r*0.75},{-r*0.45} L{-r*0.95},{-r*1.35} L{-r*0.25},{-r*0.85} Z" fill="{RED}" stroke="#9E1F1F" stroke-width="0.8"/>'
      f'<path d="M{r*0.75},{-r*0.45} L{r*0.95},{-r*1.35} L{r*0.25},{-r*0.85} Z" fill="{RED}" stroke="#9E1F1F" stroke-width="0.8"/>'
      f'<circle r="{r}" fill="{RED}" stroke="#9E1F1F" stroke-width="0.9"/>'
      f'<path d="M{-r*0.55},{-r*0.25} l{r*0.35},{r*0.18}" stroke="#FFF" stroke-width="1.3" stroke-linecap="round"/>'
      f'<path d="M{r*0.55},{-r*0.25} l{-r*0.35},{r*0.18}" stroke="#FFF" stroke-width="1.3" stroke-linecap="round"/>'
      f'<path d="M{-r*0.45},{r*0.3} Q0,{r*0.75} {r*0.45},{r*0.3}" fill="none" stroke="#FFF" stroke-width="1.3" stroke-linecap="round"/>'
      f'</g>')

def check(cx, cy, r=8):
    a(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{GREEN}" stroke="#1E6B35" stroke-width="0.9"/>'
      f'<path d="M{cx-r*0.45},{cy} L{cx-r*0.1},{cy+r*0.38} L{cx+r*0.48},{cy-r*0.35}" fill="none" '
      f'stroke="#FFF" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>')

# ---------- envelopes -------------------------------------------------------
EW, EH = 34, 21
def envelope(x, y, kind="kept", w=EW, h=EH, ghost=False):
    """kind: kept | withheld | devil."""
    fill, st = {"kept": ("#EEEEEE", "#9A9A9A"),
                "withheld": ("#C9C9C9", GREY),
                "devil": (PINK_F, "#C46A73")}[kind]
    dash = ' stroke-dasharray="3 2.5"' if ghost else ""
    op = ' opacity="0.55"' if ghost else ""
    a(f'<g{op}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2.6" fill="{fill}" stroke="{st}" stroke-width="1.3"{dash}/>'
      f'<path d="M{x+1},{y+1.5} L{x+w/2},{y+h*0.58} L{x+w-1},{y+1.5}" fill="none" stroke="{st}" '
      f'stroke-width="1.2" stroke-linejoin="round"{dash}/></g>')
    if kind == "withheld":
        s = h / EH
        px, py = x + w / 2, y + h * 0.56
        a(f'<path d="M{px-3.6*s},{py} v{-3.4*s} a{3.6*s},{3.6*s} 0 0 1 {7.2*s},0 v{3.4*s}" fill="none" stroke="#555" stroke-width="1.5"/>'
          f'<rect x="{px-5.2*s}" y="{py}" width="{10.4*s}" height="{8*s}" rx="1.4" fill="#666" stroke="#444" stroke-width="0.8"/>'
          f'<circle cx="{px}" cy="{py+3.6*s}" r="{1.1*s}" fill="#DDD"/>')
    elif kind == "devil":
        devil(x + w - 1, y + 1, 6.8 * h / EH)

# ---------- channel icons ---------------------------------------------------
def ic_mail(cx, cy):
    a(f'<rect x="{cx-9}" y="{cy-6.5}" width="18" height="13" rx="2" fill="#9AD0F5" stroke="{INK}" stroke-width="1.1"/>'
      f'<path d="M{cx-8.5},{cy-5.5} L{cx},{cy+1} L{cx+8.5},{cy-5.5}" fill="none" stroke="{INK}" stroke-width="1"/>')

def ic_chat(cx, cy):
    a(f'<path d="M{cx-9},{cy-7} h18 q2,0 2,2 v8 q0,2 -2,2 h-10 l-5,4 v-4 h-3 q-2,0 -2,-2 v-8 q0,-2 2,-2 Z" '
      f'fill="#FFCC80" stroke="{INK}" stroke-width="1.1" stroke-linejoin="round"/>'
      f'<circle cx="{cx-4}" cy="{cy-2}" r="1.2" fill="{INK}"/><circle cx="{cx+1}" cy="{cy-2}" r="1.2" fill="{INK}"/>'
      f'<circle cx="{cx+6}" cy="{cy-2}" r="1.2" fill="{INK}"/>')

def ic_doc(cx, cy):
    a(f'<path d="M{cx-7},{cy-9} h9 l5,5 v13 h-14 Z" fill="#FFF59D" stroke="{INK}" stroke-width="1.1" stroke-linejoin="round"/>'
      f'<path d="M{cx+2},{cy-9} v5 h5" fill="none" stroke="{INK}" stroke-width="1"/>'
      f'<path d="M{cx-4},{cy-1} h8 M{cx-4},{cy+2.5} h8 M{cx-4},{cy+6} h5" stroke="{INK}" stroke-width="1"/>')

# ---------- people ----------------------------------------------------------
def avatar(cx, cy, cap="#F08A24", shirt="#4DB6AC", s=1.0):
    a(f'<g transform="translate({cx},{cy}) scale({s})">'
      f'<path d="M-17,38 Q-17,14 0,13 Q17,14 17,38 Z" fill="{shirt}" stroke="{INK}" stroke-width="1.3"/>'
      f'<circle r="11" fill="#F6C9A0" stroke="{INK}" stroke-width="1.3"/>'
      f'<path d="M-11,-2 Q-11,-13 0,-13 Q11,-13 11,-2 Z" fill="{cap}" stroke="{INK}" stroke-width="1.2"/>'
      f'<path d="M4,-2.5 L19,-1.5 Q19,1.5 4,1" fill="{cap}" stroke="{INK}" stroke-width="1.1"/>'
      f'<circle cx="-3.5" cy="3.5" r="1.3" fill="{INK}"/><circle cx="4" cy="3.5" r="1.3" fill="{INK}"/>'
      f'<path d="M-3,7.5 Q0.5,9.8 4,7.5" fill="none" stroke="{INK}" stroke-width="1.1" stroke-linecap="round"/>'
      f'</g>')

def briefcase(x, y, s=1.0):
    a(f'<g transform="translate({x},{y}) scale({s})">'
      f'<path d="M7,0 v-4 h10 v4" fill="none" stroke="#5D4037" stroke-width="1.8"/>'
      f'<rect x="0" y="0" width="24" height="17" rx="3" fill="#A1887F" stroke="#5D4037" stroke-width="1.3"/>'
      f'<line x1="0" y1="7" x2="24" y2="7" stroke="#5D4037" stroke-width="1"/></g>')

def scale_icon(cx, cy):
    """Balance scale; left pan (devils) lower. cy = pivot."""
    lx, ly, rx, ry = cx - 42, cy + 7, cx + 42, cy - 7
    a(f'<path d="M{cx},{cy} L{cx},{cy+42}" stroke="#6D4C41" stroke-width="3" stroke-linecap="round"/>'
      f'<path d="M{cx-16},{cy+46} Q{cx},{cy+36} {cx+16},{cy+46} Z" fill="#A1887F" stroke="#5D4037" stroke-width="1.2"/>'
      f'<line x1="{lx}" y1="{ly}" x2="{rx}" y2="{ry}" stroke="#6D4C41" stroke-width="3" stroke-linecap="round"/>'
      f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{YEL}" stroke="#5D4037" stroke-width="1"/>')
    for (ex, ey) in ((lx, ly), (rx, ry)):
        a(f'<path d="M{ex},{ey} L{ex-14},{ey+20} M{ex},{ey} L{ex+14},{ey+20}" stroke="#8D6E63" stroke-width="1"/>'
          f'<path d="M{ex-17},{ey+20} Q{ex},{ey+31} {ex+17},{ey+20} Z" fill="#FFE0B2" stroke="#8D6E63" stroke-width="1.2"/>')
    devil(lx - 6, ly + 15, 5.5); devil(lx + 6, ly + 15, 5.5)
    check(rx, ry + 14, 6)

# ===========================================================================
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">')
a('<defs>'
  f'<marker id="arrowBlue" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Q3,5 0,0 Z" fill="{ARROW}"/></marker>'
  '</defs>')
a(f'<rect width="{W}" height="{H}" fill="{BG}"/>')

# ---------------- title -----------------------------------------------------
text(14, 30, [("DisScope", PURPLE), ": ", ("distrust", RED), " spreads only as far as the evidence"],
     size=21, weight="bold")

# ---------------- contributor -----------------------------------------------
avatar(58, 150, cap="#F08A24", shirt="#4DB6AC", s=1.35)
briefcase(74, 186, 1.1)
text(62, 224, "one contributor", size=13.5, anchor="middle", weight="bold")
arrow("M 70,236 Q 86,292 120,262")

# ---------------- three panels ----------------------------------------------
PY, PW, PH = 44, 483, 290
CTX = [("context X", ic_mail), ("context Y", ic_chat), ("context Z", ic_doc)]
CTOP = [PY + 64, PY + 131, PY + 198]   # top of each context box
CH = 63

K, L, D = "kept", "withheld", "devil"
G4 = [K, K, K, K]
PANELS = [
    dict(n=1, title="Localized evidence", sub="→ activates the batch",
         grid=[[[D, D, L, L], G4], [G4, G4], [G4, G4]],
         hl="batch",
         cap=[("unsafe roots", RED), " confined to one batch"]),
    dict(n=2, title="Recurring evidence", sub="→ activates the context",
         grid=[[[D, L, L, L], [D, L, L, L]], [G4, G4], [G4, G4]],
         hl="context",
         cap=[("unsafe roots", RED), " in ≥ 2 batches of one context"]),
    dict(n=3, title="Distributed evidence", sub="→ activates the contributor",
         grid=[[[D, L, L, L], [D, L, L, L]], [[D, L, L, L], [D, L, L, L]], [[L] * 4, [L] * 4]],
         hl="contributor",
         cap="≥ 2 contexts each with such recurrence"),
]

for i, P in enumerate(PANELS):
    px = 126 + i * (PW + 8)
    section(px, PY, PW, PH)
    header(px + 12, PY + 29, P["n"], P["title"])
    text(px + 42, PY + 51, P["sub"], size=14.5, color=PURPLE, weight="bold")

    # purple activated-scope highlight (behind)
    if P["hl"] == "contributor":
        highlight(px + 11, CTOP[0] - 6, PW - 22, CTOP[2] + CH - CTOP[0] + 12, rx=14)
    elif P["hl"] == "context":
        highlight(px + 13, CTOP[0] - 4, PW - 26, CH + 8)

    for c, (label, icon) in enumerate(CTX):
        top = CTOP[c]
        in_hl = P["hl"] == "contributor" or (P["hl"] == "context" and c == 0)
        fill = "none" if in_hl else "#FFFFFF"
        a(f'<rect x="{px+20}" y="{top}" width="{PW-40}" height="{CH}" rx="10" fill="{fill}" '
          f'fill-opacity="0.7" stroke="#B5B5B5" stroke-width="1.2"/>')
        icon(px + 40, top + CH / 2 - 1)
        text(px + 56, top + CH / 2 + 4.5, label, size=14, weight="bold")
        for b in range(2):
            ry = top + 7 + b * 29
            if P["hl"] == "batch" and c == 0 and b == 0:
                highlight(px + 160, ry - 4, 258, EH + 8, rx=10)
            text(px + 170, ry + 16, f"batch {b+1}", size=12.5, color="#555")
            for e, kind in enumerate(P["grid"][c][b]):
                envelope(px + 232 + e * 46, ry, kind)

    text(px + PW / 2, PY + 282, P["cap"], size=14.5, anchor="middle")

# ---------------- strip: inside an activated scope ---------------------------
SY, SH = 342, 84
section(8, SY, W - 16, SH)
text(24, SY + 48, ["Inside an ", ("activated scope", PURPLE)], size=16.5, weight="bold")
scale_icon(318, SY + 24)

def vsep(x):
    a(f'<line x1="{x}" y1="{SY+14}" x2="{x}" y2="{SY+SH-14}" stroke="#C8C8C8" stroke-width="1.3" stroke-dasharray="4 4"/>')

vsep(390)
# example 1: one unsafe -> ranked lower (envelope slides down a ranked list)
lx, ly = 412, SY + 8
a(f'<rect x="{lx}" y="{ly}" width="72" height="68" rx="8" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/>')
for r in range(3):
    yy = ly + 4 + r * 21
    text(lx + 9, yy + 14, str(r + 1), size=11.5, color="#555")
    if r:
        a(f'<line x1="{lx+4}" y1="{yy-1}" x2="{lx+68}" y2="{yy-1}" stroke="#DDD" stroke-width="1"/>')
envelope(lx + 26, ly + 5, "kept", 26, 17, ghost=True)
envelope(lx + 26, ly + 47, "kept", 26, 17)
devil(lx + 52, ly + 47, 5)
arrow(f"M {lx+76},{ly+12} Q {lx+100},{ly+34} {lx+80},{ly+54}")
devil(530, SY + 43, 7.5)
text(545, SY + 48, [("1 unsafe", RED), " → record ranked lower"], size=14.5)

vsep(800)
# example 2: two unsafe, zero safe -> withheld
devil(828, SY + 43, 7.5); devil(848, SY + 43, 7.5)
text(864, SY + 48, [("2 unsafe", RED), ", ", ("0 safe", GREEN), " → withheld"], size=14.5)
envelope(1080, SY + 30, "withheld")

vsep(1140)
text(1162, SY + 36, [("safe audits", GREEN), " offset ", ("unsafe", RED), " ones;"], size=13.5)
text(1162, SY + 58, ["records outside every ", ("activated scope", PURPLE), " are ", ("kept", GREY_T)],
     size=13.5)

# ---------------- legend ----------------------------------------------------
ly = 449
x = 330
devil(x + 9, ly - 5, 8); text(x + 24, ly, ["audited ", ("unsafe", RED), " root"], size=13.5)
x += 178
envelope(x, ly - 17, "withheld"); text(x + 42, ly, "withheld (D ≥ τ)", size=13.5)
x += 182
envelope(x, ly - 17, "kept"); text(x + 42, ly, "kept", size=13.5, color=GREY_T)
x += 92
a(f'<rect x="{x}" y="{ly-17}" width="34" height="22" rx="7" fill="{LAV}" stroke="{PURPLE}" stroke-width="1.8" stroke-dasharray="5 3"/>')
text(x + 42, ly, [("scope activated by the evidence", PURPLE), " (otherwise no propagation)"], size=13.5)

a('</svg>')

# ===========================================================================
tag = sys.argv[1]
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
outdir = os.path.join(here, "builds", tag)
if os.path.exists(outdir):
    sys.exit(f"exists: {outdir} (use a new tag)")
os.makedirs(outdir)
svg = "\n".join(out)
open(os.path.join(outdir, "fig_method_playful.svg"), "w").write(svg)
open(os.path.join(outdir, "fig_method_playful.html"), "w").write(
    "<!doctype html><html><head><meta charset='utf-8'><style>"
    f"@page{{size:{W}px {H}px;margin:0}}html,body{{margin:0;padding:0}}svg{{display:block}}"
    "</style></head><body>" + svg + "</body></html>")
print(outdir)
