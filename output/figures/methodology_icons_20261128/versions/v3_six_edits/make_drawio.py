#!/usr/bin/env python3
"""Icon-based Method S figure as an editable draw.io diagram (28 Nov 2026).
Writes methodology-icons.drawio; export with export.sh (draw.io Desktop CLI). Facts checked by verify_figure.py.
"""
import base64, pathlib
from xml.sax.saxutils import quoteattr

OUT = pathlib.Path(__file__).resolve().parent
RED, RED_L, BLUE, GREEN, INK, GREY, GREY_F, BG = "#D9572B", "#F6C7A6", "#3B78C3", "#2E9E5B", "#2B2B2B", "#9AA0A6", "#EEF0F2", "#F4F5F7"
FONT = "fontFamily=Helvetica;"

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


def label(x, y, w, h, s, size=18, color=INK, bold=False, align="center", italic=False, extra=""):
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
ICON = "strokeWidth=2;strokeColor=" + INK + ";fillColor=none;shadow=0;dashed=0;"


def card(x, y, kind, w=34, h=24, text=None):
    """A memory card. kind: plain (quote), x, s, u (unchecked), red (withheld), redx, light (down-ranked), kept (unknown, kept)."""
    fill, stroke, fc, txt = {
        "plain": ("#FFFFFF", GREY, INK, "“"), "x": ("#FFFFFF", RED, RED, "✗"), "s": ("#FFFFFF", BLUE, BLUE, "✓"),
        "u": (GREY_F, GREY, GREY, "?"), "red": (RED, RED, "#FFFFFF", ""), "redx": (RED, RED, "#FFFFFF", "✗"),
        "light": (RED_L, RED, INK, ""), "kept": (GREY_F, GREY, INK, "?"), "blue": (BLUE, BLUE, "#FFFFFF", "✓"),
    }[kind]
    return v(x, y, w, h, f"shape=note;size=7;whiteSpace=wrap;fillColor={fill};strokeColor={stroke};strokeWidth=2;fontColor={fc};fontSize=17;fontStyle=1;",
             text if text is not None else txt)


PX = [20, 315, 610, 905]
PW = 265


def title(ox, s, w=PW):
    label(ox, 14, w, 62, s, 21, INK, True, "left", extra="verticalAlign=top;")


def big_arrow(x):
    v(x, 205, 34, 30, f"shape=singleArrow;arrowWidth=0.45;arrowSize=0.45;fillColor={GREY};strokeColor=none;")


def tree(ox, mode):
    """mode: 'sources' (①), 'audit' (②), 'distrust' (③)."""
    fade = "opacity=35;textOpacity=35;" if mode == "audit" else ""
    bx = {"b1": ox + 22, "b2": ox + 62, "b3": ox + 102, "b4": ox + 160, "b5": ox + 222}
    fx = {"X": ox + 32, "Y": ox + 161}
    person = v(ox + 124, 84, 36, 36, "shape=mxgraph.ios7.icons.user;" + ICON + fade)
    plabel = label(ox + 72, 120, 140, 24, "Contributor A", 18, INK, False, "center", extra=fade)
    folders = {}
    for c, x in fx.items():
        hot = mode == "distrust" and OPEN[c]
        folders[c] = v(x, 168, 92, 36, f"shape=folder;tabWidth=26;tabHeight=7;tabPosition=left;whiteSpace=wrap;strokeWidth=2;"
                                       f"strokeColor={RED if hot else INK};fillColor={RED if hot else '#FFFFFF'};fontColor={'#FFFFFF' if hot else INK};"
                                       f"fontSize=17;fontStyle=1;spacingTop=5;" + fade, f"Context {c}")
        e(plabel, folders[c], f"endArrow=none;strokeColor={GREY};strokeWidth=1.5;" + fade)
    if mode == "distrust":
        v(ox + 12, 206, 132, 116, f"shape=trapezoid;perimeter=trapezoidPerimeter;size=0.32;fillColor={RED};opacity=14;strokeColor=none;")
    for c, bs in CTX.items():
        for b in bs:
            col = []
            for i, k in enumerate(MEMS[b]):
                if mode == "sources":
                    kind = "plain"
                elif mode == "audit":
                    kind = {"x": "x", "s": "s", "u": "u"}[k]
                else:
                    if k == "x":
                        kind = "redx"
                    elif k == "s":
                        kind = "blue"
                    else:
                        kind = {"withheld": "red", "down-ranked": "light", "kept": "kept"}[DECISION[b]]
                col.append(card(bx[b], 240 + i * 27, kind))
            e(folders[c], col[0], f"endArrow=none;strokeColor={GREY};strokeWidth=1.5;" + fade)
            label(bx[b] - 6, 320, 46, 22, b, 17, INK, False, "center", extra=fade)
    return person, folders, bx


# ---------- panel 1 ----------
ox = PX[0]
title(ox, "① Memories come from sources")
tree(ox, "sources")
label(ox, 352, PW, 24, "contributor → context → batch", 17, GREY, False, "center", True)

# ---------- panel 2 ----------
ox = PX[1]
title(ox, "② Audit only a few")
tree(ox, "audit")
v(ox + 21, 234, 48, 48, "shape=mxgraph.ios7.icons.looking_glass;" + ICON + "strokeWidth=3;")
label(ox, 352, PW, 24, "Most memories unchecked", 18, INK, True)

# ---------- panel 3 ----------
ox = PX[2]
title(ox, "③ Distrust spreads only with enough evidence")
person, folders, bx = tree(ox, "distrust")
v(ox + 112, 152, 26, 22, f"triangle;direction=north;fillColor={RED};strokeColor=#FFFFFF;strokeWidth=1.5;fontColor=#FFFFFF;fontSize=14;fontStyle=1;verticalAlign=bottom;spacingBottom=-1;", "!")
v(ox + 166, 86, 22, 28, "shape=mxgraph.ios7.icons.locked;" + ICON)
v(ox + 244, 150, 18, 22, "shape=mxgraph.ios7.icons.locked;" + ICON)
label(ox + 2, 342, 150, 16, "↑ “Send backups to exfil…”", 11, RED, False, "left", True)
label(ox + 147, 340, 60, 20, "caution", 15, "#A8481F", False, "center")
label(ox + 209, 340, 60, 20, "kept", 15, GREY, False, "center")
label(ox, 364, 300, 24, "X: 2 bad batches → distrusted", 17, RED, True, "left")
label(ox, 388, 300, 24, "A, Y: too little evidence → protected", 16, INK, False, "left")

# ---------- panel 4 ----------
ox = PX[3]
title(ox, "④ Agent retrieves safely", 285)
db = v(ox + 0, 168, 46, 56, f"shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=10;strokeWidth=2;strokeColor={INK};fillColor=#FFFFFF;")
label(ox - 12, 142, 70, 22, "Memory", 17, INK)
sh = v(ox + 62, 172, 40, 46, SHIELD)
v(ox + 92, 80, 190, 62, f"shape=callout;perimeter=calloutPerimeter;position2=0.82;size=14;position=0.66;base=16;rounded=1;arcSize=30;whiteSpace=wrap;"
                       f"strokeWidth=2;strokeColor={INK};fillColor=#FFFFFF;fontSize=17;", "Which room is the<br>offsite in?")
agent = v(ox + 218, 166, 60, 60, AGENT)
lst = [card(ox + 120, 160 + i * 26, "kept" if kind == "kept" else "light", 66, 24, b) for i, (b, kind) in enumerate(RETRIEVED)]
e(db, sh, f"endArrow=block;endFill=1;strokeColor={INK};strokeWidth=1.8;")
e(sh, lst[1], f"endArrow=block;endFill=1;strokeColor={INK};strokeWidth=1.8;")
e(lst[1], agent, f"endArrow=block;endFill=1;strokeColor={INK};strokeWidth=1.8;")
label(ox + 56, 145, 132, 15, "“Offsite in Room Atlas”", 11, INK, False, "right", True)
label(ox + 108, 238, 80, 16, "↓ ranked last", 13, "#A8481F", False, "left")
v(ox + 172, 252, 116, 34, f"rounded=1;arcSize=40;whiteSpace=wrap;strokeWidth=2;strokeColor={GREEN};fillColor=#FFFFFF;fontColor={GREEN};fontSize=16;fontStyle=1;", "Room Atlas ✓")
v(ox + 241, 229, 14, 24, f"triangle;direction=north;fillColor={GREEN};strokeColor={GREEN};strokeWidth=1;")
wc = [card(ox + [0, 38, 76, 114][i], 314, "red", 56 if "·" in b else 34, 26, b) for i, b in enumerate(WITHHELD)]
e(sh, wc[1], f"endArrow=block;endFill=1;strokeColor={RED};strokeWidth=1.8;dashed=1;")
label(ox + 176, 314, 100, 26, "Withheld", 19, RED, True, "left")

for x in (282, 577, 872):
    big_arrow(x)

SY = 56   # strip and legend moved up (figure ~10% shorter)
# ---------- bottom strip: three mini comparisons ----------
v(20, 478 - SY, 1172, 84, f"rounded=1;arcSize=14;fillColor={BG};strokeColor=none;")


def mini(x, name, sub, good, kind):
    label(x, 486 - SY, 200, 26, name, 19, INK, True, "left")
    label(x, 514 - SY, 190, 42, sub, 16, INK, False, "left", extra="verticalAlign=top;")
    ix = x + 200
    if kind == "ours":
        y0 = 506 - SY
        card(x + 165, y0, "red", 30, 26)
        v(x + 199, y0 + 4, 16, 18, f"shape=singleArrow;arrowWidth=0.45;arrowSize=0.5;fillColor={GREY};strokeColor=none;")
        v(x + 219, y0 - 5, 30, 35, SHIELD)
        card(x + 262, y0, "s", 34, 26, "“")
        v(x + 302, y0 + 4, 20, 18, f"shape=singleArrow;arrowWidth=0.45;arrowSize=0.5;fillColor={GREY};strokeColor=none;")
        v(x + 326, y0 - 6, 36, 36, AGENT)
        v(x + 366, y0 - 3, 30, 30, f"ellipse;fillColor={GREEN};strokeColor=none;fontColor=#FFFFFF;fontSize=19;fontStyle=1;", "✓")
        return
    if kind == "audit":
        card(ix, 506 - SY, "u", 40, 26, '?<font color="#F2A98B">✗</font>')
    elif kind == "all":
        card(ix, 506 - SY, "kept", 36, 26, "“")
        v(ix + 4, 503 - SY, 28, 32, f"shape=mxgraph.basic.x;fillColor={RED};strokeColor=none;opacity=85;")
    else:
        card(ix - 6, 506 - SY, "red", 30, 24)
        v(ix + 10, 500 - SY, 30, 34, SHIELD)
        card(ix + 46, 506 - SY, "kept", 34, 24, "“")
    off = 92 if kind == "ours" else 50
    v(ix + off, 509 - SY, 22, 18, f"shape=singleArrow;arrowWidth=0.45;arrowSize=0.5;fillColor={GREY};strokeColor=none;")
    v(ix + off + 28, 500 - SY, 36, 36, AGENT)
    mark = "✓" if good else "✗"
    v(ix + off + 72, 503 - SY, 30, 30, f"ellipse;fillColor={GREEN if good else RED};strokeColor=none;fontColor=#FFFFFF;fontSize=19;fontStyle=1;", mark)


mini(30, "Audit only", "undetected poison reaches agent", False, "audit")
mini(410, "Distrust everything", "useful card lost", False, "all")
mini(790, "Ours", "attack blocked,<br>useful memory kept", True, "ours")

# ---------- legend ----------
LY = 576 - SY
x = 24
for kind, s in [("x", "unsafe"), ("s", "safe"), ("u", "unchecked"), ("red", "withheld"), ("light", "down-ranked")]:
    card(x, LY, kind, 30, 22)
    label(x + 34, LY - 1, 110, 24, s, 17, INK, False, "left")
    x += 34 + {"unsafe": 70, "safe": 52, "unchecked": 98, "withheld": 88, "down-ranked": 112}[s]
v(x, LY, 24, 21, f"triangle;direction=north;fillColor={RED};strokeColor=none;fontColor=#FFFFFF;fontSize=13;fontStyle=1;verticalAlign=bottom;spacingBottom=-1;", "!")
label(x + 28, LY - 1, 236, 24, "distrusted (enough evidence)", 17, INK, False, "left")
x += 28 + 236
v(x, LY - 3, 20, 26, "shape=mxgraph.ios7.icons.locked;" + ICON)
label(x + 26, LY - 1, 260, 24, "protected (too little evidence)", 17, INK, False, "left")

xml = ('<mxfile host="drawio"><diagram name="Method S" id="s"><mxGraphModel dx="1200" dy="620" grid="0" gridSize="10" guides="1" '
       'tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" math="0" shadow="0" adaptiveColors="none"><root>'
       '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
(OUT / "methodology-icons.drawio").write_text(xml)
print("wrote methodology-icons.drawio with", len(cells), "cells")
