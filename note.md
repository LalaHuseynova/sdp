# Abstract notes (collect points; apply only when the owner says "rewrite the abstract")

Paper source: `paper_v10_p0fixes_20261212_overleaf/sections/00_abstract.tex`

## Point 1 — DisScope sentence is hard to read (13 Dec 2026)
**Current:**
> …and Selective Evidence Propagation (DisScope), which runs after SAFE-Mem's admission check and lets distrust grow with the evidence: from an incident's arrival batch to its context once incidents recur across batches, and to the contributor once they recur across contexts.

**Problem:** one long sentence with three ideas; "arrival batch", "context", "recur" not explained; the SAFE-Mem detail interrupts the main idea.

**Proposed (updated by Point 2: no SAFE-Mem mention):**
> …and Selective Evidence Propagation (DisScope), which widens distrust only as the evidence grows: one confirmed incident makes its batch suspect, incidents in several batches of a context extend distrust to that context, and incidents in several contexts extend it to the contributor.

## Point 2 — do not say DisScope runs on top of SAFE-Mem in the abstract (13 Dec 2026)
Owner: "in abstract we don't want to mention on the top of the safe mem."
Remove the "runs after SAFE-Mem's admission check" / "works on top of SAFE-Mem" phrase from the abstract
(the SAFE-Mem relation stays in the introduction and method). Point 1's proposed text above already follows this.

## Point 3 — remove "(one never acted)" (13 Dec 2026)
Owner: "one never acted seems extra here."
**Current:** …in a replication it admits fewer successful attacks than four published defences, which receive no audits (one never acted).
**Proposed:** …in a replication it admits fewer successful attacks than four published defences, which receive no audits.
(RandEC never acting stays reported in §5 and Appendix D.)

## Point 4 — "development data" sounds shady; say "exploratory analysis" (13 Dec 2026)
**Current:** With random audits, most attacks stay exposed under every rule (development data).
**Proposed:** In an exploratory analysis, random audits leave most attacks exposed under every rule.
(Do not just delete the qualifier: the result is from the 8 development groups, not the locked test.)

## Point 5 — last sentence uses undefined terms (Sybil, laundering, audit-aware shifts) (13 Dec 2026)
Owner: "not clear what Sybil is, what laundering is etc. Abstract introduces things before defining them."
**Current:** DisScope is evaded by Sybil identities, laundering and audit-aware shifts.
**Proposed:** An attacker can still evade DisScope by posting under several fake identities, by passing the poison through another contributor, or by placing it where audits do not look.

## Point 6 — general rule for the abstract: no term before it is explained (13 Dec 2026)
Follows from Point 5. Other terms in the current abstract a first-time reader may not know:
- "strict utility" / "net utility" → e.g. "useful answers"
- "localized" / "distributed incidents" → e.g. "when the attack sits in one batch" / "is spread over several batches"
- "provenance is uninformative" → e.g. "when the source information is missing or wrong"
- "arrival batch", "context" → explained in Point 1's sentence
- "a replication" → e.g. "in a second run"
When rewriting, either explain each in plain words or drop it.

## ✅ APPLIED 13 Dec 2026 — "rewrite the abstract"
Points 1–6 applied; abstract shortened from ~250 to 189 words (ICML target 170–190).
Backup: sections/00_abstract_before_rewrite_20261213.tex. Abstract-only PDF: /Users/ulkerhuseynova/Downloads/abstract_20261213_2046.pdf.
Dropped for length (still in the paper body): the published-defences comparison, the LoCoMo two-session leak, the uninformative-provenance failure.

## Point 7 — "(e.g., an inbox)" not professional (13 Dec 2026) ✅ applied
Abstract now says "channel" instead of "context (e.g., an inbox)"; Method §3 says "context c (a channel, e.g. an inbox)" so the terms connect. Abstract = 186 words. PDF: ~/Downloads/abstract_20261213_2049.pdf

## Point 8 — reviewer-style feedback on the abstract (13 Dec 2026) — DRAFT, not applied
Concerns: (1) 0% blocking is conditional on audit coverage; say 'audit-confirmed poisoned record'. (2) explain advantage over first-incident batch exclusion; mention where escalation matters; don't imply every level is validated. (3) name metrics and comparators (strict answer utility; innocent contributor's retrievable facts). (4) state what the controlled evaluation varies. (5) say what carries over to LoCoMo. (6) end with the bounded lesson.
Fact checks: attacks share a batch with audit-CONFIRMED poisoned seeds ✓; LoCoMo net utility DisScope 46.9 vs 30.8 (plain) and 55.0 vs 43.7 (SAFE-Mem) at 0.4% ASR → 11–16 points ✓; 69 vs 92 = innocent B's retrievable useful facts after 1 false flag, held-out, retrieval level ✓; Batch-wide(τ) misses spread incidents (72.9% vs 0) ✓; contributor level never helps as a defence → not claimed.
To verify in the paper (not abstract): LoCoMo uncertainty should resample conversations, not answers.

**Draft (189 words):**

> LLM agents store memories written by others, but an auditor can check only a few records. Once an audit confirms a poisoned record, how far should distrust spread to unaudited records around it? Too little leaves the attacker's other records retrievable; too much discards the same source's useful content. We propose Selective Evidence Propagation (DisScope), which widens exclusion only as confirmed incidents accumulate: a single incident only down-ranks its delivery batch, while incidents recurring across batches or channels exclude the channel or contributor. A controlled evaluation varies how confirmed incidents relate to unaudited poison. On 24 held-out MPBench groups where every attack shares a batch with an audit-confirmed poisoned record, DisScope blocks all scored attacks, as channel- and contributor-wide exclusion do, while achieving 91.0% strict answer utility versus their 65.8%. On eight LoCoMo conversations it retains 11–16 more points of net utility at equal attack success. Batch-only rules either miss incidents spread across batches or, if they exclude at the first incident, keep 69% of an innocent contributor's retrievable facts after one false accusation, versus 92% for DisScope. Protection depends on audits finding the poison and on reliable provenance.

## ✅ APPLIED 13 Dec 2026 — polished abstract (owner's version of Point 8), 192 words
Backup: sections/00_abstract_before_polish_20261213.tex. PDF: ~/Downloads/abstract_20261213_2101.pdf. Body still ≤ 8 pages, 0 errors.
Open question raised: do the experiments isolate scope escalation from requiring repeated evidence? → see reply; B-τ isolates escalation, B-1 isolates repeated evidence; contributor level not isolated.

## ✅ APPLIED 13 Dec 2026 — final reviewer fixes (Point 9), 193 words
Escalation rule written per threshold (two batches of a channel → channel; recurring findings in two channels → contributor);
LoCoMo comparators named (+16.1 plain, +11.3 SAFE-Mem memory, percentage points, same 0.4% ASR); batch-only claim scoped
to the tested rules; metric names: strict answer utility / net utility / retrievable useful facts.
Backup: sections/00_abstract_before_final_20261213.tex. PDF: ~/Downloads/abstract_20261213_2130.pdf

## Point 10 — content-filter sentence not professional (13 Dec 2026)
Owner: "DisScope leaves none" does not sound professional (ICML submission).
Old: A content filter given the same audits leaves 78% of unaudited attacks retrievable; DisScope leaves none.
New: Given identical audits, a content-matching filter leaves 78% of unaudited attack records retrievable, versus 0% for DisScope.

## Point 11 — owner wording for the rule sentences + full formal draft (13 Dec 2026) ✅ APPLIED (abstract_20261213_2151.pdf)
"Recurring findings across two channels" replaced by "the same pattern in two channels": the method defines it exactly (contributor scope needs >=4 unsafe AND 2 qualifying contexts, each with >=2 unsafe in >=2 batches; 03_method.tex eq. support).
Draft (190 words):
LLM agents store memories written by others, but audits cover few records. How far should an audit finding extend distrust to unaudited records? Too little leaves attacks retrievable; too much discards useful content. We propose Selective Evidence Propagation (DisScope), which scales distrust with audit evidence. A single finding lowers the retrieval priority of its delivery batch. Findings in two batches of a channel trigger channel-wide exclusion; the same pattern in two channels triggers contributor-wide exclusion. Our controlled evaluation varies how audited incidents relate to unaudited poison. On 24 held-out MPBench groups, where every attack shares a batch with audit-confirmed poison, DisScope blocks all scored attacks, as channel- and contributor-wide exclusion do, with 91.0% strict answer utility versus their 65.8%. Given identical audits, a content-matching filter leaves 78% of unaudited attack records retrievable, versus 0% for DisScope. On eight LoCoMo conversations, DisScope improves net utility over both by 11–16 percentage points at equal attack success. Tested batch-only rules either miss poison spread across batches or, after one incorrect audit verdict, retain 69% of an innocent contributor's useful facts, versus 92% for DisScope. Protection requires audits that find poison and reliable provenance.

## Point 12 — external abstract review (2.5/5) (13 Dec 2026) ✅ APPLIED with rename to "Distrust Scoping (DisScope)" (abstract_20261213_2159.pdf); title still says "Selective Evidence Propagation"
Valid for the abstract: (a) add one hard-case number (random audits / shuffled provenance); (b) say why attacks are blocked (two findings in a batch -> batch excluded; one finding only lowers rank); define "retrievable" (= in the top-k); (c) name/acronym mismatch (Selective Evidence Propagation vs DisScope) — owner decision; (d) fewer numbers (keep 2-3); (e) define batch/channel/contributor in one clause; drop "scored"; (f) simplify the batch-only sentence; (g) mention adaptive attackers (Sybil/relay/audit-aware) are tested and evade.
Partly wrong in the review: one poison per batch in the same channel IS caught (channel rule; distributed cell 0%); baselines include four published defences; CIs exist in the paper (LoCoMo: verify they resample conversations).
Needs the paper, not the abstract: principled threshold justification; larger scale.
Stray "y": not in abstract_20261213_2153.pdf text (starts with "Abstract"); likely a crop edge in an older file.

## Point 13 — owner ending (LoCoMo 11–16 + exploratory stress tests + "complements, not replaces") (13 Dec 2026) ✅ APPLIED, 200 words, abstract_20261213_2204.pdf
