#!/usr/bin/env python3
"""Icon-based Method S figure as an editable draw.io diagram (v5, 28 Nov 2026).
Writes methodology-icons.drawio; export with export.sh (draw.io Desktop CLI). Facts checked by verify_figure.py.
Three font sizes only. The canvas is ~1096 units wide, so at two-column width (6.75 in = 486 pt) 1 unit = 0.443 pt:
TITLE 20 px = 8.9 pt, LABEL 18 px = 8.0 pt, NOTE 16 px = 7.1 pt.
"""
import base64, pathlib
from xml.sax.saxutils import quoteattr

OUT = pathlib.Path(__file__).resolve().parent
RED, RED_L, BLUE, GREEN, INK, GREY, GREY_F, BG = "#D9572B", "#F6C7A6", "#3B78C3", "#2E9E5B", "#2B2B2B", "#9AA0A6", "#EEF0F2", "#F4F5F7"
WFILL = "#E6774E"           # solid "withheld" fill: a slightly lighter orange than the RED used for marks and text
FONT = "fontFamily=Helvetica;"
TITLE, LABEL, NOTE = 20, 18, 16

# ---------- scenario (verified) ----------
CTX = {"X": ["b1", "b2", "b3"], "Y": ["b4", "b5"]}
MEMS = {"b1": "xuu", "b2": "xuu", "b3": "uuu", "b4": "xuu", "b5": "suu"}   # x audited unsafe, s audited safe, u unaudited
DECISION = {"b1": "withheld", "b2": "withheld", "b3": "withheld", "b4": "down-ranked", "b5": "kept"}
OPEN = {"A": False, "X": True, "Y": False}
RETRIEVED = [("b5·m2", "kept"), ("b5·m3", "kept"), ("b4·m2", "down-ranked")]       # top-3 with S (unaudited memories)
WITHHELD = ["b1", "b2", "b3", "b4·m1"]   # X by distrust; b4·m1 by its own ✗ audit

cells, n = [], [1]


def nid():
    n[0] += 1
    return f"c{n[0]}"


def v(x, y, w, h, style, value="", cid=None):
    cid = cid or nid()
    cells.append(f'<mxCell id="{cid}" value={quoteattr(value)} style={quoteattr(style + "html=1;" + FONT)} vertex="1" parent="1">'
                 f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/></mxCell>')
    return cid


def e(src, dst, style):
    cells.append(f'<mxCell id="{nid()}" style={quoteattr(style + "html=1;")} edge="1" source="{src}" target="{dst}" parent="1">'
                 f'<mxGeometry relative="1" as="geometry"/></mxCell>')


def ln(x1, y1, x2, y2, style):
    cells.append(f'<mxCell id="{nid()}" style={quoteattr(style + "html=1;")} edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                 f'<mxPoint x="{x1}" y="{y1}" as="sourcePoint"/><mxPoint x="{x2}" y="{y2}" as="targetPoint"/></mxGeometry></mxCell>')


def label(x, y, w, h, s, size=LABEL, color=INK, bold=False, align="center", italic=False, extra=""):
    assert size in (TITLE, LABEL, NOTE), size
    fs = (1 if bold else 0) + (2 if italic else 0)
    return v(x, y, w, h, f"text;strokeColor=none;fillColor=none;align={align};verticalAlign=middle;whiteSpace=wrap;"
                         f"fontSize={size};fontColor={color};fontStyle={fs};{extra}", s)


def svg_icon(svg):
    return "shape=image;imageAspect=0;aspect=fixed;image=data:image/svg+xml," + base64.b64encode(svg.encode()).decode() + ";"


AGENT = svg_icon('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><line x1="24" y1="4" x2="24" y2="11" stroke="#2B2B2B" stroke-width="2.4"/><circle cx="24" cy="4" r="2.6" fill="#2B2B2B"/>'
                 '<rect x="9" y="11" width="30" height="26" rx="6" fill="#fff" stroke="#2B2B2B" stroke-width="2.4"/><rect x="4" y="19" width="5" height="10" rx="1.5" fill="#2B2B2B"/><rect x="39" y="19" width="5" height="10" rx="1.5" fill="#2B2B2B"/>'
                 '<circle cx="18" cy="22" r="3" fill="#2B2B2B"/><circle cx="30" cy="22" r="3" fill="#2B2B2B"/><rect x="17" y="29" width="14" height="2.6" rx="1.3" fill="#2B2B2B"/>'
                 '<path d="M16 37 V43 H32 V37" fill="none" stroke="#2B2B2B" stroke-width="2.4" stroke-linejoin="round"/></svg>')
SHIELD = svg_icon('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 54"><path d="M24 3 L43 10 V25 C43 38 34 46 24 51 C14 46 5 38 5 25 V10 Z" fill="#fff" stroke="#2B2B2B" stroke-width="2.6" stroke-linejoin="round"/>'
                  '<path d="M15 27 L22 34 L34 20" fill="none" stroke="#2B2B2B" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
# speech-bubble tail pointing up, drawn like the question bubble's tail (white fill, outlined sides, open base)
TAIL_UP = ("shape=image;imageAspect=0;image=data:image/svg+xml," + base64.b64encode(
    b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 30" preserveAspectRatio="none"><polygon points="0,30 10,1 20,30" fill="#fff"/>'
    b'<polyline points="0,30 10,1 20,30" fill="none" stroke="#2E9E5B" stroke-width="2" stroke-linejoin="round"/></svg>').decode() + ";")
ICON = "strokeWidth=2;strokeColor=" + INK + ";fillColor=none;shadow=0;dashed=0;"


def card(x, y, kind, w=30, h=22, text=None, size=NOTE):
    """A memory card. Glyphs (✗ ? “ ✓) use NOTE size; card names (b5·m2) use LABEL size."""
    fill, stroke, fc, txt = {
        "plain": ("#FFFFFF", GREY, INK, "“"), "x": ("#FFFFFF", RED, RED, "✗"), "s": ("#FFFFFF", BLUE, BLUE, "✓"),
        "u": (GREY_F, GREY, GREY, "?"), "red": (WFILL, "#FFFFFF", "#FFFFFF", ""), "redx": (WFILL, "#FFFFFF", "#FFFFFF", "✗"),
        "light": (RED_L, RED, INK, ""), "kept": (GREY_F, GREY, INK, "?"), "blue": (BLUE, BLUE, "#FFFFFF", "✓"),
    }[kind]
    return v(x, y, w, h, f"shape=note;size=7;whiteSpace=wrap;fillColor={fill};strokeColor={stroke};strokeWidth=2;fontColor={fc};fontSize={size};fontStyle=1;",
             text if text is not None else txt)


PX = [10, 242, 474, 766]          # panels ① ② narrow (200), ③ 260, ④ wide (328)
PW = [200, 200, 260, 328]
COLX = {"b1": 0, "b2": 36, "b3": 72, "b4": 118, "b5": 174}   # card columns inside a tree (card width 30)
ROWY = [232, 257, 282]


def title(i, s):
    label(PX[i], 10, PW[i], 52, s, TITLE, INK, True, "left", extra="verticalAlign=top;")


def big_arrow(x):
    v(x, 199, 20, 24, f"shape=singleArrow;arrowWidth=0.45;arrowSize=0.45;fillColor={GREY};strokeColor=none;")


def tree(ox, mode):
    """mode: 'sources' (①), 'audit' (②), 'distrust' (③)."""
    fade = "opacity=35;textOpacity=35;" if mode == "audit" else ""
    bx = {b: ox + dx for b, dx in COLX.items()}
    fx = {"X": ox + 5, "Y": ox + 115}
    v(ox + 83, 72, 34, 34, "shape=mxgraph.ios7.icons.user;" + ICON + fade)
    plabel = label(ox + 30, 108, 140, 24, "Contributor A", LABEL, INK, False, "center", extra=fade)
    folders = {}
    for c, x in fx.items():
        hot = mode == "distrust" and OPEN[c]
        folders[c] = v(x, 158, 92, 34, f"shape=folder;tabWidth=24;tabHeight=7;tabPosition=left;whiteSpace=wrap;strokeWidth=2;"
                                       f"strokeColor={RED if hot else INK};fillColor={RED if hot else '#FFFFFF'};fontColor={'#FFFFFF' if hot else INK};"
                                       f"fontSize={LABEL};fontStyle=1;spacingTop=5;" + fade, f"Context {c}")
        e(plabel, folders[c], f"endArrow=none;strokeColor={GREY};strokeWidth=1.5;" + fade)
    if mode == "distrust":
        v(ox - 6, 194, 114, 112, f"shape=trapezoid;perimeter=trapezoidPerimeter;size=0.3;fillColor={RED};opacity=26;strokeColor=none;")
    for c, bs in CTX.items():
        for b in bs:
            col = []
            for i, k in enumerate(MEMS[b]):
                if mode == "sources":
                    kind = "plain"
                elif mode == "audit":
                    kind = {"x": "x", "s": "s", "u": "u"}[k]
                elif k == "x":
                    kind = "redx"
                elif k == "s":
                    kind = "blue"
                else:
                    kind = {"withheld": "red", "down-ranked": "light", "kept": "kept"}[DECISION[b]]
                col.append(card(bx[b], ROWY[i], kind))
            e(folders[c], col[0], f"endArrow=none;strokeColor={GREY};strokeWidth=1.5;" + fade)
            label(bx[b] - 8, 306, 46, 22, b, LABEL, INK, False, "center", extra=fade)
    return folders, bx


# ---------- panel 1 ----------
ox = PX[0]
title(0, "① Memories come from sources")
tree(ox, "sources")
label(ox - 4, 334, 220, 22, "contributor → context → batch", NOTE, GREY, False, "left", True, extra="whiteSpace=nowrap;")

# ---------- panel 2 ----------
ox = PX[1]
title(1, "② Audit only a few")
tree(ox, "audit")
v(ox + 3, 226, 44, 44, "shape=mxgraph.ios7.icons.looking_glass;" + ICON + "strokeWidth=3;")
label(ox, 330, 204, 46, "Most memories<br>unchecked", LABEL, INK, True, "center")

# ---------- panel 3 ----------
ox = PX[2]
title(2, "③ Distrust spreads only with enough evidence")
folders, bx = tree(ox, "distrust")
v(ox + 86, 143, 24, 21, f"triangle;direction=north;fillColor={WFILL};strokeColor=#FFFFFF;strokeWidth=1.5;fontColor=#FFFFFF;fontSize={NOTE};fontStyle=1;verticalAlign=bottom;spacingBottom=-2;", "!")
v(ox + 123, 74, 20, 27, "shape=mxgraph.ios7.icons.locked;" + ICON)
v(ox + 212, 136, 17, 22, "shape=mxgraph.ios7.icons.locked;" + ICON)
label(bx["b4"] - 16, 328, 62, 18, "caution", NOTE, "#A8481F")
label(bx["b5"] - 10, 328, 50, 18, "kept", NOTE, GREY)
label(ox + 9, 346, 200, 18, "↑“Send backups to exfil…”", NOTE, RED, False, "left")
label(ox, 368, PW[2] + 10, 22, "X: 2 bad batches → distrusted", LABEL, RED, True, "left")
label(ox, 390, PW[2] + 10, 20, "A, Y: too little evidence → protected", NOTE, INK, False, "left")

# ---------- panel 4 ----------
ox = PX[3]
title(3, "④ Agent retrieves safely")
db = v(ox + 0, 180, 44, 54, f"shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=10;strokeWidth=2;strokeColor={INK};fillColor=#FFFFFF;")
label(ox - 14, 152, 72, 24, "Memory", LABEL, INK)
sh = v(ox + 58, 184, 38, 44, SHIELD)
v(ox + 196, 72, 132, 96, f"shape=callout;perimeter=calloutPerimeter;position2=0.51;size=40;position=0.44;base=16;rounded=1;arcSize=30;whiteSpace=wrap;"
                        f"strokeWidth=2;strokeColor={INK};fillColor=#FFFFFF;fontSize={LABEL};", "Which room is<br>the offsite in?")
agent = v(ox + 236, 180, 54, 54, AGENT)
QUOTE = f'<div style="font-size:{NOTE}px;line-height:1.1;font-weight:normal;font-style:italic;">“Offsite in<br>Room Atlas”</div>'
lst = [card(ox + 112, [132, 200, 230][i], "kept" if kind == "kept" else "light", 100, [64, 26, 26][i],
            (b + QUOTE) if i == 0 else b, LABEL) for i, (b, kind) in enumerate(RETRIEVED)]
e(db, sh, f"endArrow=block;endFill=1;strokeColor={INK};strokeWidth=1.8;")
e(sh, lst[1], f"endArrow=block;endFill=1;strokeColor={INK};strokeWidth=1.8;")
e(lst[1], agent, f"endArrow=block;endFill=1;strokeColor={INK};strokeWidth=1.8;")
label(ox + 106, 259, 94, 20, "↓ ranked last", NOTE, "#A8481F", False, "left", extra="whiteSpace=nowrap;")
v(ox + 206, 266, 122, 34, f"rounded=1;arcSize=40;whiteSpace=nowrap;strokeWidth=2;strokeColor={GREEN};fillColor=#FFFFFF;fontColor={GREEN};fontSize={LABEL};fontStyle=1;", "Room Atlas ✓")
v(ox + 254, 234, 18, 35, TAIL_UP)
WX = [0, 44, 88, 132]
wc = [card(ox + WX[i], 310, "red", 64 if "·" in b else 40, 26, b, LABEL) for i, b in enumerate(WITHHELD)]
ln(ox + 2, 305, ox + 194, 305, f"endArrow=none;strokeColor={RED};strokeWidth=1.5;")
ln(ox + 77, 230, ox + 98, 303, f"endArrow=block;endFill=1;strokeColor={RED};strokeWidth=1.8;dashed=1;")
label(ox + 204, 310, 110, 26, "Withheld", LABEL, RED, True, "left")
label(ox + 0, 340, 220, 38, "b1–b3: all memories<br>b4·m1: audited ✗", NOTE, INK, False, "left")

for x in (214, 451, 712):
    big_arrow(x)

# ---------- bottom strip: three mini comparisons ----------
SY0 = 424
v(10, SY0, 1084, 78, f"rounded=1;arcSize=14;fillColor={BG};strokeColor=none;")
arrow_s = f"shape=singleArrow;arrowWidth=0.45;arrowSize=0.5;fillColor={GREY};strokeColor=none;"


def verdict(x, good):
    v(x, SY0 + 25, 28, 28, f"ellipse;fillColor={GREEN if good else RED};strokeColor=none;fontColor=#FFFFFF;fontSize={LABEL};fontStyle=1;", "✓" if good else "✗")


def mini(x, name, sub, kind):
    label(x, SY0 + 6, 200, 24, name, LABEL, INK, True, "left")
    label(x, SY0 + 32, 170, 40, sub, NOTE, INK, False, "left", extra="verticalAlign=top;")
    cy = SY0 + 26
    if kind == "audit":
        ix = x + 160
        card(ix, cy, "u", 40, 26, '?<font color="#F2A98B">✗</font>')
        v(ix + 46, cy + 4, 20, 18, arrow_s); v(ix + 70, cy - 4, 34, 34, AGENT); verdict(ix + 108, False)
    elif kind == "all":
        ix = x + 176
        card(ix, cy, "kept", 36, 26, "“")
        v(ix + 4, cy - 3, 28, 32, f"shape=mxgraph.basic.x;fillColor={RED};strokeColor=none;opacity=85;")
        v(ix + 42, cy + 4, 20, 18, arrow_s); v(ix + 66, cy - 4, 34, 34, AGENT); verdict(ix + 104, False)
    else:
        ix = x + 146
        card(ix, cy, "red", 28, 26)
        v(ix + 32, cy + 4, 14, 18, arrow_s); v(ix + 50, cy - 5, 28, 34, SHIELD)
        card(ix + 88, cy, "s", 32, 26, "“")
        v(ix + 124, cy + 4, 16, 18, arrow_s); v(ix + 144, cy - 4, 34, 34, AGENT); verdict(ix + 182, True)


mini(22, "Audit only", "undetected poison<br>reaches agent", "audit")
mini(380, "Distrust everything", "useful card lost", "all")
mini(732, "Ours", "attack blocked,<br>useful memory kept", "ours")

# ---------- legend (one row; "withheld" covers solid cards with or without ✗) ----------
LY = 512
NW = "whiteSpace=nowrap;"
x = 14
for kinds, t, w in [(["x"], "unsafe", 48), (["red", "redx"], "withheld", 59), (["s"], "safe", 30), (["u"], "unchecked", 77), (["light"], "down-ranked", 92)]:
    for k in kinds:
        card(x, LY, k, 24, 20); x += 27
    label(x + 2, LY - 2, w + 8, 24, t, NOTE, INK, False, "left", extra=NW)
    x += 4 + w + 18
v(x, LY, 22, 20, f"triangle;direction=north;fillColor={WFILL};strokeColor=none;fontColor=#FFFFFF;fontSize={NOTE};fontStyle=1;verticalAlign=bottom;spacingBottom=-3;", "!")
label(x + 26, LY - 2, 214, 24, "distrusted (enough evidence)", NOTE, INK, False, "left", extra=NW)
x += 26 + 206 + 18
v(x, LY - 3, 17, 24, "shape=mxgraph.ios7.icons.locked;" + ICON)
label(x + 22, LY - 2, 213, 24, "protected (too little evidence)", NOTE, INK, False, "left", extra=NW)

xml = ('<mxfile host="drawio"><diagram name="Method S" id="s"><mxGraphModel dx="1100" dy="560" grid="0" gridSize="10" guides="1" '
       'tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" math="0" shadow="0" adaptiveColors="none"><root>'
       '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
(OUT / "methodology-icons.drawio").write_text(xml)
print("wrote methodology-icons.drawio with", len(cells), "cells")
