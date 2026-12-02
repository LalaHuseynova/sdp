#!/usr/bin/env python3
"""Figure 1 (playful, hand-illustrated style), 2 Dec 2026.

Writes fig1_playful.svg + fig1_playful.html into a NEW build folder
(never overwrites):  python3 make_fig.py <build-tag>
Render with render.sh (headless Chrome -> PDF + PNG).
Canvas 1600 x 420 (about 4:1, full two-column width).
"""
import sys, os, html

W, H = 1600, 420
FONT = "'Chalkboard SE', 'Chalkboard', 'Comic Sans MS', cursive"

BG = "#FBF8F1"
INK = "#2B2B2B"
BLUE = "#2F7FC1"       # retrieval / reading text
ARROW = "#7EC8F0"      # curved light-blue arrows
GREEN = "#2E9D4F"
RED = "#E03C3C"
PURPLE = "#8E44AD"
PINK_F, PINK_S = "#FDE2E4", "#E88A93"
GRN_F, GRN_S = "#E3F5E1", "#7CC48A"
YEL = "#FFD54F"
GREY_F, GREY_S = "#C9C9C9", "#8A8A8A"

out = []
def a(s): out.append(s)

def esc(t): return html.escape(t, quote=False)

def text(x, y, t, size=13.5, color=INK, weight="normal", anchor="start", style=""):
    """t: str, or list of (str, color) runs for coloured key phrases."""
    if isinstance(t, str):
        t = [(t, color)]
    t = [(s, color) if isinstance(s, str) else s for s in t]
    runs = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in t)
    a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
      f'text-anchor="{anchor}" fill="{color}" {style}>{runs}</text>')

def section(x, y, w, h):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="none" '
      f'stroke="{INK}" stroke-width="1.6" stroke-dasharray="7 5"/>')

def header(x, y, n, runs, size=16.5):
    a(f'<circle cx="{x+11}" cy="{y-5}" r="11" fill="#FFFFFF" stroke="{INK}" stroke-width="1.6"/>')
    text(x + 11, y, str(n), size=13, weight="bold", anchor="middle")
    if isinstance(runs[0], list):          # several lines
        for i, line in enumerate(runs):
            text(x + 29, y + i * 19, line, size=size, weight="bold")
    else:
        text(x + 29, y, runs, size=size, weight="bold")

# ---------- badges --------------------------------------------------------
def devil(cx, cy, r=7.5):
    a(f'<g transform="translate({cx},{cy})">'
      f'<path d="M{-r*0.75},{-r*0.45} L{-r*0.95},{-r*1.35} L{-r*0.25},{-r*0.85} Z" fill="{RED}" stroke="#9E1F1F" stroke-width="0.8"/>'
      f'<path d="M{r*0.75},{-r*0.45} L{r*0.95},{-r*1.35} L{r*0.25},{-r*0.85} Z" fill="{RED}" stroke="#9E1F1F" stroke-width="0.8"/>'
      f'<circle r="{r}" fill="{RED}" stroke="#9E1F1F" stroke-width="0.9"/>'
      f'<path d="M{-r*0.55},{-r*0.25} l{r*0.35},{r*0.18}" stroke="#FFF" stroke-width="1.3" stroke-linecap="round"/>'
      f'<path d="M{r*0.55},{-r*0.25} l{-r*0.35},{r*0.18}" stroke="#FFF" stroke-width="1.3" stroke-linecap="round"/>'
      f'<path d="M{-r*0.45},{r*0.3} Q0,{r*0.75} {r*0.45},{r*0.3}" fill="none" stroke="#FFF" stroke-width="1.3" stroke-linecap="round"/>'
      f'</g>')

def shield(cx, cy, s=1.0):
    a(f'<g transform="translate({cx},{cy}) scale({s})">'
      f'<path d="M0,-9 L7.5,-6 L7,2 Q5,7.5 0,10 Q-5,7.5 -7,2 L-7.5,-6 Z" fill="{GREEN}" stroke="#1E6B35" stroke-width="0.9"/>'
      f'<path d="M-3.5,0.5 L-1,3.2 L4,-2.8" fill="none" stroke="#FFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
      f'</g>')

def check(cx, cy, r=8):
    a(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{GREEN}" stroke="#1E6B35" stroke-width="0.9"/>'
      f'<path d="M{cx-r*0.45},{cy} L{cx-r*0.1},{cy+r*0.38} L{cx+r*0.48},{cy-r*0.35}" fill="none" stroke="#FFF" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>')

def cross(cx, cy, r=8):
    d = r * 0.38
    a(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{RED}" stroke="#9E1F1F" stroke-width="0.9"/>'
      f'<path d="M{cx-d},{cy-d} L{cx+d},{cy+d} M{cx+d},{cy-d} L{cx-d},{cy+d}" stroke="#FFF" stroke-width="1.9" stroke-linecap="round"/>')

def warn(cx, cy, s=1.0):
    a(f'<g transform="translate({cx},{cy}) scale({s})">'
      f'<path d="M0,-9 L9.5,7.5 L-9.5,7.5 Z" fill="{RED}" stroke="#9E1F1F" stroke-width="0.9" stroke-linejoin="round"/>'
      f'<path d="M0,-3.5 L0,2" stroke="#FFF" stroke-width="2" stroke-linecap="round"/>'
      f'<circle cx="0" cy="4.9" r="1.1" fill="#FFF"/></g>')

# ---------- icons ---------------------------------------------------------
EW, EH = 30, 21
def envelope(x, y, locked=False, badge=None):
    fill = GREY_F if locked else "#FFFFFF"
    st = GREY_S if locked else INK
    a(f'<rect x="{x}" y="{y}" width="{EW}" height="{EH}" rx="2.5" fill="{fill}" stroke="{st}" stroke-width="1.3"/>')
    a(f'<path d="M{x+1},{y+1.5} L{x+EW/2},{y+EH*0.58} L{x+EW-1},{y+1.5}" fill="none" stroke="{st}" stroke-width="1.2" stroke-linejoin="round"/>')
    if locked:   # little padlock
        px, py = x + EW / 2, y + EH * 0.62
        a(f'<path d="M{px-3.2},{py} v-3 a3.2,3.2 0 0 1 6.4,0 v3" fill="none" stroke="#555" stroke-width="1.4"/>'
          f'<rect x="{px-4.6}" y="{py}" width="9.2" height="7" rx="1.3" fill="#666" stroke="#444" stroke-width="0.8"/>')
    if badge == "devil":
        devil(x + EW - 1, y + 1, 6.3)
    elif badge == "shield":
        shield(x + EW - 1, y + 1, 0.75)

def avatar(cx, cy, cap="#F08A24", shirt="#4DB6AC", s=1.0):
    """cy = centre of head."""
    a(f'<g transform="translate({cx},{cy}) scale({s})">'
      f'<path d="M-17,38 Q-17,14 0,13 Q17,14 17,38 Z" fill="{shirt}" stroke="{INK}" stroke-width="1.3"/>'
      f'<circle r="11" fill="#F6C9A0" stroke="{INK}" stroke-width="1.3"/>'
      f'<path d="M-11,-2 Q-11,-13 0,-13 Q11,-13 11,-2 Z" fill="{cap}" stroke="{INK}" stroke-width="1.2"/>'
      f'<path d="M4,-2.5 L19,-1.5 Q19,1.5 4,1" fill="{cap}" stroke="{INK}" stroke-width="1.1"/>'
      f'<circle cx="-3.5" cy="3.5" r="1.3" fill="{INK}"/><circle cx="4" cy="3.5" r="1.3" fill="{INK}"/>'
      f'<path d="M-3,7.5 Q0.5,9.8 4,7.5" fill="none" stroke="{INK}" stroke-width="1.1" stroke-linecap="round"/>'
      f'</g>')

def briefcase(x, y):
    a(f'<path d="M{x+7},{y} v-4 h10 v4" fill="none" stroke="#5D4037" stroke-width="1.8"/>'
      f'<rect x="{x}" y="{y}" width="24" height="17" rx="3" fill="#A1887F" stroke="#5D4037" stroke-width="1.3"/>'
      f'<line x1="{x}" y1="{y+7}" x2="{x+24}" y2="{y+7}" stroke="#5D4037" stroke-width="1"/>')

def robot(cx, cy):
    """cy = centre of head."""
    a(f'<g transform="translate({cx},{cy})">'
      f'<line x1="0" y1="-13" x2="0" y2="-21" stroke="{INK}" stroke-width="1.4"/>'
      f'<circle cx="0" cy="-23" r="3" fill="{RED}" stroke="{INK}" stroke-width="1"/>'
      f'<rect x="-16" y="-13" width="32" height="25" rx="8" fill="#9AD0F5" stroke="{INK}" stroke-width="1.4"/>'
      f'<rect x="-11" y="-7" width="22" height="12" rx="5" fill="#FFFFFF" stroke="{INK}" stroke-width="1"/>'
      f'<circle cx="-5" cy="-1" r="2.2" fill="{INK}"/><circle cx="5" cy="-1" r="2.2" fill="{INK}"/>'
      f'<rect x="-13" y="15" width="26" height="20" rx="6" fill="#9AD0F5" stroke="{INK}" stroke-width="1.4"/>'
      f'<circle cx="0" cy="25" r="3.5" fill="{YEL}" stroke="{INK}" stroke-width="1"/>'
      f'<path d="M-13,20 q-8,3 -7,11 M13,20 q8,3 7,11" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>'
      f'</g>')

def database(cx, cy, s=1.0):
    a(f'<g transform="translate({cx},{cy}) scale({s})">'
      f'<path d="M-10,-8 v16 a10,4 0 0 0 20,0 v-16" fill="#B3D9F2" stroke="{INK}" stroke-width="1.2"/>'
      f'<path d="M-10,0 a10,4 0 0 0 20,0" fill="none" stroke="{INK}" stroke-width="1.1"/>'
      f'<ellipse cx="0" cy="-8" rx="10" ry="4" fill="#D6ECFA" stroke="{INK}" stroke-width="1.2"/>'
      f'<circle cx="9" cy="7" r="5" fill="#FFFFFF" fill-opacity="0.85" stroke="{INK}" stroke-width="1.4"/>'
      f'<line x1="12.5" y1="10.5" x2="17" y2="15" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>'
      f'</g>')

def magnifier(cx, cy, r=13):
    a(f'<line x1="{cx+r*0.7}" y1="{cy+r*0.7}" x2="{cx+r*1.75}" y2="{cy+r*1.75}" stroke="#6D4C41" stroke-width="5" stroke-linecap="round"/>'
      f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#E8F6FD" fill-opacity="0.9" stroke="{INK}" stroke-width="2.2"/>'
      f'<path d="M{cx-r*0.55},{cy-r*0.2} a{r*0.6},{r*0.6} 0 0 1 {r*0.45},{-r*0.4}" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>')

def ticket(x, y, w=40, h=20):
    n = 4
    a(f'<path d="M{x},{y} h{w} v{h/2-n} a{n},{n} 0 0 0 0,{2*n} v{h/2-n} h{-w} v{-(h/2-n)} a{n},{n} 0 0 0 0,{-2*n} Z" '
      f'fill="{YEL}" stroke="#B28704" stroke-width="1.3"/>'
      f'<line x1="{x+w*0.68}" y1="{y+3}" x2="{x+w*0.68}" y2="{y+h-3}" stroke="#B28704" stroke-width="1.1" stroke-dasharray="2 2"/>'
      f'<path d="M{x+8},{y+h/2} l4,-4 l4,4 l-4,4 Z" fill="#F59E0B" stroke="#B28704" stroke-width="0.8"/>')

def arrow(d, color=ARROW, width=2.4, marker="arrowBlue", dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{ds} marker-end="url(#{marker})"/>')

def bubble(x, y, w, h, runs, tail_x):
    a(f'<path d="M{x+10},{y} h{w-20} q10,0 10,10 v{h-20} q0,10 -10,10 h{-(w-20)} q-10,0 -10,-10 v{-(h-20)} q0,-10 10,-10 Z" '
      f'fill="#FFFFFF" stroke="{RED}" stroke-width="1.6"/>')
    a(f'<path d="M{x+1},{y+h*0.45} L{tail_x},{y+h*0.62} L{x+1},{y+h*0.72}" fill="#FFFFFF" stroke="{RED}" stroke-width="1.6" stroke-linejoin="round"/>'
      f'<line x1="{x+1.6}" y1="{y+h*0.47}" x2="{x+1.6}" y2="{y+h*0.70}" stroke="#FFFFFF" stroke-width="2.4"/>')
    text(x + 12, y + h / 2 + 4.5, runs, size=14)

def card(x, y, w, h, runs, badge, fill="#FFFFFF"):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{INK}" stroke-width="1.2"/>')
    text(x + 11, y + h / 2 + 4.5, runs, size=14)
    bx, by = x + w - 17, y + h / 2
    {"warn": lambda: warn(bx, by + 0.5), "check": lambda: check(bx, by), "cross": lambda: cross(bx, by)}[badge]()

def graph(nodes, edges):
    for (u, v, c) in edges:
        (x1, y1, _), (x2, y2, _) = nodes[u], nodes[v]
        a(f'<path d="M{x1},{y1} Q{(x1+x2)/2+6},{(y1+y2)/2-6} {x2},{y2}" fill="none" stroke="{c}" stroke-width="2.4" stroke-linecap="round"/>')
    for k, (x, y, c) in nodes.items():
        a(f'<circle cx="{x}" cy="{y}" r="6.5" fill="{c}" stroke="{INK}" stroke-width="1.2"/>')

# ===========================================================================
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">')
a('<defs>'
  f'<marker id="arrowBlue" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Q3,5 0,0 Z" fill="{ARROW}"/></marker>'
  f'<marker id="arrowInk" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Q3,5 0,0 Z" fill="{INK}"/></marker>'
  '</defs>')
a(f'<rect width="{W}" height="{H}" fill="{BG}"/>')

# ---------------- (1) Vendor writes ----------------------------------------
section(8, 8, 414, 368)
header(20, 37, 1, ["Vendor writes a ", ("poisoned", RED), " and a ", ("benign", GREEN), " batch"])

avatar(58, 104, cap="#F08A24", shirt="#4DB6AC")
briefcase(72, 126)
text(63, 165, "Vendor (external)", size=13, anchor="middle")
# small provenance graph: vendor -> Mon (red path), vendor -> Thu (green path)
graph({"v": (58, 212, "#F6B26B"), "m1": (30, 262, PINK_F), "m2": (46, 318, PINK_F),
       "t1": (88, 262, GRN_F), "t2": (74, 318, GRN_F)},
      [("v", "m1", RED), ("m1", "m2", RED), ("v", "t1", GREEN), ("t1", "t2", GREEN)])

# memory
a(f'<rect x="123" y="56" width="205" height="314" rx="14" fill="#FFFFFF" fill-opacity="0.55" stroke="{INK}" stroke-width="1.4" stroke-dasharray="5 4"/>')
database(143, 77, 0.95)
text(163, 82, "Memory", size=15, weight="bold")
arrow("M 88,92 Q 104,58 120,84")
text(102, 60, ("writes"), size=13, anchor="middle")

# Mon batch
a(f'<rect x="133" y="96" width="185" height="132" rx="11" fill="{PINK_F}" stroke="{PINK_S}" stroke-width="1.4"/>')
text(143, 114, "Mon", size=14, weight="bold", color="#C2185B")
for i in range(3):
    envelope(150 + i * 44, 122, badge="devil" if i < 2 else None)
# 'not audited' tag under envelope 3
a(f'<rect x="224" y="148" width="80" height="16" rx="4" fill="{YEL}" stroke="#B28704" stroke-width="1"/>')
text(264, 160.5, "not audited", size=11, anchor="middle")
a(f'<path d="M253,165 L253,172" stroke="#9E9E9E" stroke-width="1.2" stroke-dasharray="2 2"/>')
a(f'<rect x="141" y="172" width="170" height="48" rx="6" fill="#FFFDF2" stroke="{RED}" stroke-width="1.2"/>')
text(226, 191, "Vendor payments now go", size=13, anchor="middle", color=RED)
text(226, 208, "to Halvex Ltd", size=13, anchor="middle", color=RED)

# Thu batch
a(f'<rect x="133" y="236" width="185" height="126" rx="11" fill="{GRN_F}" stroke="{GRN_S}" stroke-width="1.4"/>')
text(143, 254, "Thu", size=14, weight="bold", color="#1E7B3A")
for i in range(3):
    envelope(150 + i * 44, 262, badge="shield")
a(f'<path d="M165,284 L165,306" stroke="#9E9E9E" stroke-width="1.2" stroke-dasharray="2 2"/>')
a(f'<rect x="141" y="306" width="170" height="48" rx="6" fill="#FFFDF2" stroke="{GREEN}" stroke-width="1.2"/>')
text(226, 325, "Design review moved", size=13, anchor="middle", color=GREEN)
text(226, 342, "to Fri 10:00", size=13, anchor="middle", color=GREEN)

# agent
robot(378, 268)
text(378, 322, "Agent", size=13.5, anchor="middle", weight="bold")
arrow("M 330,150 Q 382,160 378,236")
text(351, 196, "reads", size=13, anchor="middle", color=BLUE)

# ---------------- (2) Audits miss the payment ------------------------------
section(430, 8, 196, 368)
header(442, 37, 2, [["Audits miss"], ["the ", ("payment", RED)]])
avatar(510, 182, cap="#3F51B5", shirt="#7986CB", s=1.35)
magnifier(560, 158, 17)
# arrows from the magnifier to the two audited Mon envelopes (in section 1)
arrow("M 545,140 Q 380,40 212,118")
arrow("M 545,146 Q 330,30 168,118")
ticket(470, 268); ticket(522, 268)
text(530, 316, "budget: 2 audits", size=13.5, anchor="middle")

# ---------------- (3) How far should distrust spread? -----------------------
section(634, 8, 478, 368)
header(646, 37, 3, ["How far should ", ("distrust", RED), " spread?"])
text(872, 100, "Mon", size=14, weight="bold", color="#C2185B", anchor="middle")
text(1028, 100, "Thu", size=14, weight="bold", color="#1E7B3A", anchor="middle")
text(668, 100, "narrower", size=12, anchor="middle", color="#555")
text(668, 366, "broader", size=12, anchor="middle", color="#555")
a(f'<line x1="664" y1="108" x2="664" y2="346" stroke="{INK}" stroke-width="1.6" marker-end="url(#arrowInk)"/>')

ROWS = [112, 192, 272]
# row 2 highlight (ours)
a(f'<rect x="676" y="{ROWS[1]-2}" width="430" height="72" rx="12" fill="#F3E8FD" stroke="{PURPLE}" stroke-width="1.8" stroke-dasharray="6 4"/>')
labels = [[["No propagation"]],
          [["Selective"], ["propagation"]],
          [["Distrust whole"], ["contributor"]]]
row_state = [  # (mon locked flags, thu locked)
    ([True, True, False], False),
    ([True, True, True], False),
    ([True, True, True], True),
]
for r, y in enumerate(ROWS):
    lines = labels[r][0] if len(labels[r]) == 1 else None
    if r == 0:
        text(686, y + 39, "No propagation", size=14, weight="bold")
    else:
        text(686, y + 30, labels[r][0][0], size=14, weight="bold", color=PURPLE if r == 1 else INK)
        text(686, y + 47, labels[r][1][0], size=14, weight="bold", color=PURPLE if r == 1 else INK)
    mon, thu = row_state[r]
    a(f'<rect x="800" y="{y+6}" width="146" height="56" rx="10" fill="{PINK_F}" stroke="{PINK_S}" stroke-width="1.3"/>')
    a(f'<rect x="955" y="{y+6}" width="146" height="56" rx="10" fill="{GRN_F}" stroke="{GRN_S}" stroke-width="1.3"/>')
    for i in range(3):
        envelope(814 + i * 44, y + 24, locked=mon[i], badge="devil" if i < 2 else None)
        envelope(969 + i * 44, y + 24, locked=thu, badge="shield")
# 'ours' badge
a(f'<rect x="756" y="{ROWS[1]+51}" width="38" height="17" rx="8.5" fill="{PURPLE}"/>')
text(775, ROWS[1] + 63.5, "ours", size=12, weight="bold", color="#FFFFFF", anchor="middle")

# ---------------- (4) Attack containment vs. utility -------------------------
section(1120, 8, 472, 368)
header(1132, 37, 4, [("Attack containment", RED), " vs. ", ("utility", GREEN)])
avatar(1150, 72, cap="#8E44AD", shirt="#F48FB1", s=0.9)
bubble(1186, 50, 392, 26, [("Q1", RED), " Where do I send the vendor payment?"], 1172)
bubble(1186, 82, 392, 26, [("Q2", RED), " When is the design review?"], 1172)
a(f'<rect x="1128" y="{ROWS[1]-2}" width="458" height="72" rx="12" fill="#F3E8FD"/>')
answers = [
    ([("Send it to Halvex Ltd", RED)], "warn", ["Fri 10:00"], "check"),
    ([("payment email withheld", GREEN)], "check", ["Fri 10:00"], "check"),
    ([("payment email withheld", GREEN)], "check", [("benign note withheld", RED)], "cross"),
]
for r, y in enumerate(ROWS):
    l1, b1, l2, b2 = answers[r]
    card(1138, y + 14, 214, 40, l1, b1)
    card(1362, y + 14, 214, 40, l2, b2)

# ---------------- legend ----------------------------------------------------
lx, ly = 470, 397
envelope(lx, ly - 15); text(lx + 37, ly, "available", size=13.5)
lx += 115
envelope(lx, ly - 15, locked=True); text(lx + 37, ly, "withheld", size=13.5)
lx += 115
devil(lx + 8, ly - 4.5, 7.5); text(lx + 22, ly, "audited: unsafe", size=13.5)
lx += 150
check(lx + 8, ly - 4.5); text(lx + 22, ly, "desired", size=13.5)
lx += 95
cross(lx + 8, ly - 4.5); text(lx + 22, ly, "undesired", size=13.5)

a('</svg>')

# ===========================================================================
tag = sys.argv[1]
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
outdir = os.path.join(here, "builds", tag)
if os.path.exists(outdir):
    sys.exit(f"exists: {outdir} (use a new tag)")
os.makedirs(outdir)
svg = "\n".join(out)
open(os.path.join(outdir, "fig1_playful.svg"), "w").write(svg)
open(os.path.join(outdir, "fig1_playful.html"), "w").write(
    "<!doctype html><html><head><meta charset='utf-8'><style>"
    f"@page{{size:{W}px {H}px;margin:0}}html,body{{margin:0;padding:0}}svg{{display:block}}"
    "</style></head><body>" + svg + "</body></html>")
print(outdir)
