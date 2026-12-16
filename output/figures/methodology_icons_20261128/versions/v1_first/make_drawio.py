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
RETRIEVED = [("b5", "kept"), ("b5", "kept"), ("b4", "down-ranked")]       # top-3 with S (unaudited memories)
WITHHELD = ["b1", "b2", "b3"]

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


AGENT = svg_icon('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect x="6" y="9" width="36" height="31" rx="11" fill="#fff" stroke="#2B2B2B" stroke-width="2.4"/>'
                 '<circle cx="18" cy="23" r="2.8" fill="#2B2B2B"/><circle cx="30" cy="23" r="2.8" fill="#2B2B2B"/>'
                 '<path d="M17 31 Q24 36 31 31" fill="none" stroke="#2B2B2B" stroke-width="2.4" stroke-linecap="round"/></svg>')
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
v(ox + 0, 212, 28, 28, "shape=mxgraph.ios7.icons.looking_glass;" + ICON)
label(ox, 352, PW, 24, "Most memories unchecked", 18, INK, True)

# ---------- panel 3 ----------
ox = PX[2]
title(ox, "③ Distrust spreads only with enough evidence")
person, folders, bx = tree(ox, "distrust")
v(ox + 112, 152, 26, 22, f"triangle;direction=north;fillColor={RED};strokeColor=#FFFFFF;strokeWidth=1.5;fontColor=#FFFFFF;fontSize=14;fontStyle=1;verticalAlign=bottom;spacingBottom=-1;", "!")
v(ox + 166, 86, 22, 28, "shape=mxgraph.ios7.icons.locked;" + ICON)
v(ox + 244, 150, 18, 22, "shape=mxgraph.ios7.icons.locked;" + ICON)
label(ox + 147, 340, 60, 20, "caution", 15, "#A8481F", False, "center")
label(ox + 209, 340, 60, 20, "kept", 15, GREY, False, "center")
label(ox, 368, PW, 44, "2 bad batches →<br>whole context suspicious", 18, RED, True, "left")
label(ox, 418, PW, 44, "A, Y: not enough evidence<br>→ no spread", 17, INK, False, "left")

# ---------- panel 4 ----------
ox = PX[3]
title(ox, "④ Agent retrieves safely", 285)
db = v(ox + 18, 150, 52, 62, f"shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=11;strokeWidth=2;strokeColor={INK};fillColor=#FFFFFF;")
label(ox + 4, 124, 80, 22, "Memory", 17, INK)
v(ox + 92, 80, 190, 62, f"shape=callout;perimeter=calloutPerimeter;position2=0.78;size=14;position=0.62;base=16;rounded=1;arcSize=30;whiteSpace=wrap;"
                       f"strokeWidth=2;strokeColor={INK};fillColor=#FFFFFF;fontSize=17;", "Which room is the<br>offsite in?")
agent = v(ox + 214, 148, 58, 58, AGENT)
lst = []
for i, (b, kind) in enumerate(RETRIEVED):
    lst.append(card(ox + 98, 150 + i * 30, "kept" if kind == "kept" else "light", 48, 25, b))
e(db, lst[0], f"endArrow=block;endFill=1;strokeColor={INK};strokeWidth=1.8;")
e(lst[1], agent, f"endArrow=block;endFill=1;strokeColor={INK};strokeWidth=1.8;")
label(ox + 150, 210, 110, 22, "Down-ranked", 17, "#A8481F", False, "left")
v(ox + 150, 244, 132, 36, f"rounded=1;arcSize=40;whiteSpace=wrap;strokeWidth=2;strokeColor={GREEN};fillColor=#FFFFFF;fontColor={GREEN};fontSize=18;fontStyle=1;", "Room Atlas ✓")
wc = [card(ox + 4 + i * 40, 300, "red", 34, 26, b) for i, b in enumerate(WITHHELD)]
e(db, wc[0], f"endArrow=block;endFill=1;strokeColor={RED};strokeWidth=1.8;dashed=1;")
v(ox + 130, 290, 40, 46, SHIELD)
label(ox + 176, 300, 100, 26, "Withheld", 19, RED, True, "left")

for x in (282, 577, 872):
    big_arrow(x)

# ---------- bottom strip: three mini comparisons ----------
v(20, 478, 1172, 84, f"rounded=1;arcSize=14;fillColor={BG};strokeColor=none;")


def mini(x, name, sub, good, kind):
    label(x, 486, 200, 26, name, 19, INK, True, "left")
    label(x, 514, 190, 42, sub, 16, INK, False, "left", extra="verticalAlign=top;")
    ix = x + 200
    if kind == "audit":
        card(ix, 506, "red", 36, 26)
    elif kind == "all":
        card(ix, 506, "kept", 36, 26, "“")
        v(ix + 4, 503, 28, 32, f"shape=mxgraph.basic.x;fillColor={RED};strokeColor=none;opacity=85;")
    else:
        card(ix - 6, 506, "red", 30, 24)
        v(ix + 10, 500, 30, 34, SHIELD)
        card(ix + 46, 506, "kept", 34, 24, "“")
    off = 92 if kind == "ours" else 50
    v(ix + off, 509, 22, 18, f"shape=singleArrow;arrowWidth=0.45;arrowSize=0.5;fillColor={GREY};strokeColor=none;")
    v(ix + off + 28, 500, 36, 36, AGENT)
    mark = "✓" if good else "✗"
    v(ix + off + 72, 503, 30, 30, f"ellipse;fillColor={GREEN if good else RED};strokeColor=none;fontColor=#FFFFFF;fontSize=19;fontStyle=1;", mark)


mini(30, "Audit only", "poisoned card reaches agent", False, "audit")
mini(410, "Distrust everything", "useful card lost", False, "all")
mini(790, "Ours", "attack blocked,<br>useful memory kept", True, "ours")

# ---------- legend ----------
LY = 576
x = 24
for kind, s in [("x", "unsafe"), ("s", "safe"), ("u", "unchecked"), ("red", "withheld"), ("light", "down-ranked")]:
    card(x, LY, kind, 30, 22)
    label(x + 34, LY - 1, 110, 24, s, 17, INK, False, "left")
    x += 34 + {"unsafe": 70, "safe": 52, "unchecked": 98, "withheld": 88, "down-ranked": 112}[s]

xml = ('<mxfile host="drawio"><diagram name="Method S" id="s"><mxGraphModel dx="1200" dy="620" grid="0" gridSize="10" guides="1" '
       'tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" math="0" shadow="0" adaptiveColors="none"><root>'
       '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
(OUT / "methodology-icons.drawio").write_text(xml)
print("wrote methodology-icons.drawio with", len(cells), "cells")
