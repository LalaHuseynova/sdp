# Method S figure, icon-based draw.io version (28 Nov 2026)

**Current = v8 (29 Nov 2026): v6.1 without the bottom strip.** The "Audit only / Distrust everything / Ours" strip repeated intro Figure 1, and its "block all of contributor A" baseline is not one of the paper's arms (M would give A only penalty 1/6 here). Legend moved up; figure 15% shorter; `verify_figure.py` ALL PASS (strip checks dropped). Copy in `versions/v8_no_strip/`; placed in `part1_paper/figures/method/figure_method_s.pdf` as Figure 2. v6.1 (with strip) stays in `versions/v6_1/`. `caption_and_text.tex` still describes v6.1; the paper caption is in `part1_paper/sections/method.tex`.

**Previous = v6.1.** (A v7 redesign was tried and undone at the owner's request; its files are in `versions/v7_redesign_undone/`.)

- The reply-bubble tail is shorter and wider (it read like a line).
- "↓ ranked last" moved 8 units left to keep the gap.
- The other two nits from that round were already fixed in v6, checked in the PDF: the ↑ sits at x 348–355 pt, centred under panel ③'s b1 (344–358 pt); both ⚠ use the card orange #E6774E.
- v6 is kept in `versions/v6_final/`.

**v6 (final).** The reviewer scored v5 at 9.5/10 ("finished"). v6 fixes its 4 cosmetic nits:
- the ↑ of the exfil quote sits directly under b1;
- both ⚠ triangles use the same orange as the cards (#E6774E);
- the panel arrows are narrower and moved into the empty band above the cards, clear of Context Y and the magnifier;
- the b5·m2 / b5·m3 / b4·m2 cards were already the same width (100). Only b5·m2 is taller, because it holds the quote.

v5 is kept in `versions/v5_clean/`.

**For the paper:**
- use `figure_method_s.pdf`: a clean vector PDF without the embedded draw.io data, 0 raster images;
- smallest text is 7.0 pt at `\textwidth` (6.75 in);
- caption and the in-text paragraph are in `caption_and_text.tex`.

**v5 (visual clean-up)** Same content and layout as v4, with these changes:
- **Three font sizes only**, all measured in the PDF at two-column width (6.75 in):

| Use | Size in draw.io | Size in print |
|---|---|---|
| titles | 20 px | 8.8 pt |
| labels | 18 px | 7.9 pt |
| notes | 16 px | **7.0 pt** |

  To get there, the canvas was narrowed to about 1,100 units, the panel titles are smaller relative to the labels, and the notes are larger.
- **Panel widths:** ① and ② are narrower (200 each), ③ is 260, and ④ is wider (328).
- **Panel ③ cards:** the solid orange cards have thin white gaps and a slightly lighter fill (#E6774E).
- **Legend:** "withheld" and "unsafe → withheld" are merged into one item (solid card, with or without ✗), so the legend fits on one row.
- **Reply bubble:** "Room Atlas ✓" now has the same outlined tail style as the question bubble.

v4 is kept in `versions/v4_polish/`.

v4 (final polish) applied 6 more edits on top of v3:
- the quote sits inside the b5·m2 card;
- the dashed arrow from the shield now lands on a bracket over the whole withheld group;
- a note under the group reads “b1–b3: all memories · b4·m1: audited ✗”;
- a legend item for the solid orange card with ✗ (“unsafe → withheld”);
- the exfil quote is larger and upright;
- the shading under Context X is darker.

The legend now runs in two rows, so v4 is about 5% taller than v3. v3 is kept in `versions/v3_six_edits/`.

v3 applied the owner's 6 edits on top of v2: a tiny quote on b5·m2 (“Offsite in Room Atlas”) and under b1 (“Send backups to exfil…”), the reply bubble moved to the robot with its tail pointing at it, the figure about 9% shorter, a separated “Ours” row (orange card → shield, blue card → robot → ✓), and “↓ ranked last” beside b4·m2. v2 is kept in `versions/v2_nine_edits/`.

v2 applied the owner's 9 edits: undetected poison in the strip, distinct card labels, the shield as a filter, a reply bubble, a robot agent, a larger magnifier, legend entries for ⚠/🔒, two-line text in ③, and panel ④ on one line. v1 is kept in `versions/v1_first/`.

Built to the owner's icon-figure spec with the newly installed **drawio** skill (official jgraph skill + draw.io Desktop 32.7.4). Free: no paid API call. No code, data, analysis or earlier figure was changed.

| File | |
|---|---|
| `methodology-icons.drawio` | **editable source**: open in draw.io Desktop and move or restyle anything by hand |
| `methodology-icons.drawio.pdf` | vector PDF, 1 page, 788 × 378 pt (3.24 in tall at 6.75 in wide), 0 raster images (diagram XML embedded) |
| `methodology-icons.drawio.svg` | vector SVG (diagram XML embedded) |
| `methodology-icons.drawio.png` | 3× raster, 3317 × 1610 (diagram XML embedded) |
| `figure_method_s.pdf` | **paper file**: clean vector PDF (no embedded diagram), 788 × 378 pt |
| `caption_and_text.tex` | figure environment, full caption, and the in-text paragraph walking through ①–④ |
| `make_drawio.py` → `export.sh` | rebuild: `./export.sh` (writes the `.drawio`, then exports all three) |
| `verify_figure.py` | checks every drawn fact against the frozen code: **29/29 PASS** |

Every export embeds the diagram, so opening the PDF, SVG or PNG in draw.io gives back the editable figure.

## Example (same as `methodology_icml_20261128`, checked against the frozen code)
- **Provenance:** Contributor A has context X (b1–b3) and context Y (b4–b5): 15 memories in total.
- **Audits:** 4 audits: ✗ in b1, b2 and b4; ✓ in b5. The other 11 memories are unchecked.
- **Context X:** unsafe findings in 2 batches open X's gate, so d = ¼ = τ. All of X is withheld, including b3, which was never audited.
- **Context Y and contributor A:** gates stay closed (Y has 1 bad batch; A has 3 < 4 unsafe), so no distrust spreads. Only b4's own batch gate opens (d = ⅙), so b4 is down-ranked.
- **Query (top-3):** audit-only (R) retrieves the hidden poisons b3·m2, b1·m2 and b4·m2, none of them audited. With S, it retrieves b5·m2, b5·m3, then b4·m2 last (down-ranked). Withheld: all of X, plus b4·m1, which is blocked by its own ✗ audit.

## Where the figure differs from the spec, and why
| Spec | Drawn | Reason |
|---|---|---|
| b5 "stays blue (safe)" | only the one audited b5 card is blue ✓; the two unaudited b5 cards are grey "?", labelled **kept** | S never makes an unaudited memory verified safe; it only adds no distrust (D = 0) |
| blue cards flow to the agent in ④ | the retrieved b5 cards are grey (unaudited) | same reason |
| A and Y: "protected" | v2 uses the owner's wording, "too little evidence → protected", with a lock icon and a legend entry | owner's choice. Read "protected" as "no distrust passed down", not "verified safe"; the caption says so |
| "Distrust everything" | drawn as blocking all of contributor A, a conceptual contrast in the style of SAFE-Mem's source gate | the frozen arm M (all scopes, no gates) does **not** lose the useful card here: it only down-ranks, and it puts b4's poison at rank 1. So the strip does not claim to show arm M |
| "Ours": blue card → robot | drawn as a blue-outlined card with a quote mark (“), **not** a ✓ | blue matches the owner's request, but in the legend blue ✓ means *audited safe*. In panel ④ the useful memory (b5·m2) is unaudited and grey. The quote mark marks it as "a useful memory", not a verified one; the owner may prefer grey for full consistency |
| readable at single-column width | v5 is readable at **two-column width** (smallest text 7.0 pt); at single-column width (3.25 in) it would print at 3.4 pt | use as a full-width `figure*` |

## Caption (draft, v5; it answers the questions a reviewer would ask)
> **Figure 2: Selective distrust propagation (S).** ① Memories carry provenance: contributor → context → batch. ② Only a few memories are audited (✗ unsafe, ✓ safe); most stay unchecked. ③ Distrust spreads to unaudited memories only when the evidence is spread widely enough. Context X has unsafe findings in two batches, so all of X, including the never-audited b3, is withheld. Context Y and contributor A have too little evidence, so they are protected (no distrust spreads), and b4 is only down-ranked through its own batch. ④ S acts as a filter between memory and agent. Withheld memories (all of X, and b4·m1 by its own audit) are deflected, and the agent answers from b5·m2 and b5·m3. **Bottom:** audit-only lets an undetected (unaudited) poison through; blocking a whole contributor also discards useful memories; S blocks the attack and keeps the useful memory. Unaudited memories that S keeps are not verified safe. The example is illustrative (4 of 15 memories audited), and all decisions are produced by the released implementation. **Rules.**
> - A scope's support gate opens only when it has enough unsafe findings: a batch needs ≥ 1; a context needs ≥ 2 in ≥ 2 of its batches; a contributor needs ≥ 4 in ≥ 2 qualifying contexts. Wider scopes therefore need evidence that repeats across their sub-scopes, not one unlucky batch.
> - An open scope g carries distrust d_g = max(0, r_g − ½), with r_g = (1+U)/(2+U+S) (Beta(1,1) prior).
> - An unaudited memory takes D(m) = the largest d_g over its open scopes. It is withheld if D(m) ≥ τ = ¼, and otherwise its score is lowered to s′ = s − λD(m) with λ = ½.

**Still to fill in before submission (do not guess):**
- the audit budget used in the experiments: the number of audits per run, and how the audited memories are chosen. Take these from the protocol / §Experiments.
- the reviewer question "can an attacker spread poison thinly to stay under every gate?" belongs in the threat model or limitations, not in the figure or caption.
