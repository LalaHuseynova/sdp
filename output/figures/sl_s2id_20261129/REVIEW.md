# SL and S2-ID figure drafts (29 Nov 2026) — internal review, not integrated

Nothing under `paper/`, `src/` or `research_data/` was modified. All files are in this folder.

**Start here:** `builds/review_r4/review.pdf` (all four figures at ICML print size, with captions).

| Figure | Variant | Size | Source | Render |
|---|---|---|---|---|
| SL | B: memory → policy table → answers | full width | `src/sl_vB.tex` | `builds/final_sl_vB/` |
| SL | A: provenance link vs. content link | single column | `src/sl_vA.tex` | `builds/final_sl_vA/` |
| S2-ID | B: memory → per-query context → answers | full width | `src/s2id_vB.tex` | `builds/final_s2id_vB/` |
| S2-ID | A: query → SL context → gate → result | single column | `src/s2id_vA.tex` | `builds/final_s2id_vA_2/` |

Captions: `captions.tex` (paste-ready, uses the paper's `\armS`, `\citep`, `\cref`).
Earlier iterations: `builds/*_r1 … _r6`. Shared style: `src/ext_style.tex` (Figure 1's palette and icons, copied). Build: `./build.sh <file> <width> <new-tag>`.

## Accuracy checks against code and Appendix C
- **SL** (`lineage.py`): matches only claims of roots that have an *unsafe audit* (any, incl. superseded); cosine ≥ 0.8 on MiniLM claim vectors; principal claims exempt; skipped if the claim is verified safe for the use; creates no evidence. The figure therefore relays a copy of an **audited** claim. A copy of the *unaudited* payment email from Figure 1 would not be caught.
- **S** withholds the vendor batch only because it has **two** unsafe roots (gate needs pen = τ), as in Figure 1.
- **S2-ID** (`sv2.py _GatedReader`): runs after SL retrieval; if the recorded verdict is SENSITIVE and any served entry is non-principal, `entries=()`. The whole context goes, **principal entries included**. The figure shows this cost ("own note too"). Non-sensitive queries are unchanged.
- The paraphrase in the S2-ID figure is labelled "cos < 0.8, not audited", so the gain is visibly not from SL.

## Reviewer-style critique and changes
- r1: text overflowed panels; panel 3 bubbles overflowed. Fixed by rebalancing panel widths.
- The vendor quote spanned two envelopes, so it was unclear which one was audited. Fixed: one-line quote on the audited envelope.
- A "why" column ("Is B's copy linked?" / "Query gate") states the mechanism in each row, so the reader does not have to infer it.
- S2-ID showed SL in grey but the SL figure showed it in blue. Unified: purple = S (as in Figure 1); blue = Appendix-C extension.
- S2-ID outcome is amber ("trade-off"), not green. Emptying the context also removes legitimate memory, so marking it as a plain success would overclaim.
- Single-column S2-ID used `\tiny` labels (≈5 pt at print size). Raised to `\scriptsize`.
- Remaining nits: the full-width variants keep Figure 1's `\tiny` pills (same as Figure 1). The "Sender B" naming matches the paper's innocent contributor "B".

## Placement recommendation
In the latest build (`paper/build_20261129_fig1refine/final2/paper/main.pdf`), references start on page 7. Related Work and Conclusion are still unwritten, so at most about one page is left.

1. **S2-ID → main text, single-column variant A, in §5 next to the Sybil/laundering figure.** H4 (S2-ID − S) is a main-text hypothesis. Its mechanism is a query-level rule, which differs in kind from S's provenance scopes. Readers are likely to misread it (e.g., as linking Sybils) or miss its cost (it empties the whole context on sensitive queries). A 1/8-page figure prevents both. Caption must keep "exploratory" and the cost.
2. **SL → Appendix C.1, full-width variant B.** Its rule fits in one sentence (cosine ≥ 0.8 to an unsafe-audited claim), and its effect is narrow (unlinked relays, H5). The text explains it adequately; the figure helps an appendix reader without spending main-text space.
3. S2-ID variant B → Appendix C.3 if a fuller version is wanted there.

**Fallback if page 8 is tight:** both figures go to the appendix, and S2-ID is the first figure to drop from the main text. Both are post-hoc extensions, and giving either a main-text figure risks presenting them as contributions.
