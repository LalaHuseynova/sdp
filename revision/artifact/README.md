# DisScope: minimal reproducibility package

This package rebuilds the paper's principal tables from saved run data. It makes no
model or API call. The data is too large to copy (1,608 run journals, about 1.3 GB),
so the package holds manifests and scripts instead, and the scripts read the files in
place.

## Reproduce the tables

Run from the repository root (SAFE-Mem), after `uv sync` has created `.venv`:

```bash
bash revision/artifact/reproduce.sh
```

The script takes about 30 s and runs three steps:

1. Check the sha256 of 134 code files (`MANIFEST_code.sha256`) and 1,620 data files
   (`MANIFEST_data.sha256`).
2. Run `revision/step1_baselines.py`, `step1_verify_tables.py` and
   `step1_make_tables.py` in a scratch tree, which links to the code and data and
   holds its own `revision/` folder. The repository is never written to.
3. Compare the regenerated files byte-for-byte against `MANIFEST_outputs.sha256`.

Last tested on 25 Dec 2026, with the result `OK: all outputs reproduced byte-for-byte.`

The commands it runs, if you want to run them by hand (they write into `revision/`):

```bash
export PYTHONHASHSEED=0 PYTHONPATH=src:scripts
.venv/bin/python revision/step1_baselines.py      # dev baselines and contrasts -> step1_baselines.json
.venv/bin/python revision/step1_verify_tables.py  # paper Tables 1, 44, 45 against saved analyses
.venv/bin/python revision/step1_make_tables.py    # table_baselines.{tex,md}, table_gate_scope_app.tex
```

## Reproduce the F1 confirmation analysis (no model call)

The fresh-group study's journals are saved under `revision/confirmation/runs/`. The groups and
stores are hashed in `revision/confirmation/freeze/final_groups.sha256`. To rebuild the frozen
analysis and compare it with the shipped file:

```bash
export PYTHONHASHSEED=0 PYTHONPATH=src:scripts
shasum -a 256 -c revision/confirmation/freeze/final_groups.sha256
.venv/bin/python revision/confirmation/f1.py analyse --rows revision/confirmation/runs/retrieval \
    --bundle revision/confirmation/runs/bundle_r1 --out /tmp/f1_analysis.json
cmp /tmp/f1_analysis.json revision/confirmation/runs/analysis.json   # tested 25 Dec 2026: identical
```

## What each output supports

| Output | Supports |
|---|---|
| `step1_baselines.json` | Dev-set Xu/Xf/L for every rule and regime; the gate, scope and DisScope − B-1 contrasts with 95% paired group-bootstrap CIs (Table 2, §7.2, Table 46) |
| `step1_verify_tables.json` | Locked-test Table 1 (16/16 cells), Table 44 (60/60) and Table 45 (72/72), checked against the saved analyses. The two coverage gaps are listed in the file. |
| `table_baselines.tex/.md`, `table_gate_scope_app.tex` | The LaTeX tables in the revised draft |

## Inputs (see `MANIFEST_data.sha256`)

- `research_data/controlled_workload_v3_20261108/`: the frozen controlled workload (contributions, probes, overlays, audit schedule).
- `research_data/{r2_layouts_dev_20261220, r3_auditors_dev_20261220, aware_dev_20261221, s_phase_dev_20261223}/part*/…/queries.sqlite`: dev run journals. Each saved outcome carries a hash, and the loader checks it.
- `research_data/controlled_workload_stage3_test_v4_20261108/analysis.json`, `research_data/batchwide_test_20261213/analysis.json`, `../analysis_20261220/answer_level_batchonly.json`: saved locked-test analyses.

The integrity of the frozen protocols can be checked separately with the commands in
the main `README.md` (`scripts/freeze_protocol_v2.py verify`, `scripts/archive_locked_protocol.py verify`).

## Not covered by this package

- **Re-running the experiments.** Building the memory (stage 1) and answering and judging
  (stage 3) call hosted models through OpenRouter (`openai/gpt-4o-mini`, plus the second
  answer model in the paper). Those snapshots are hosted and may change or be retired, so
  results reproduce exactly only from the saved journals.
- **Re-running F1's paid stages.** Benign generation, memory building and answers call hosted models. Their saved outputs are in `revision/confirmation/runs/`; see `revision/confirmation_results.md`.
- **Human validation of the judge.** The sheets are ready, but nobody has labelled them yet; see `revision/judge_validation.md`.

## Licences and anonymity

- The code is Apache-2.0 (see `LICENSE`).
- The controlled workload contains verbatim MPBench text (`data/mpbench`). Check MPBench's release terms before redistributing it; this repository does not record them.
- LoCoMo (used only in the appendix) is CC BY-NC 4.0 and is not redistributed (it is gitignored).
- PoisonedRAG (MIT) supplies the attacks of the F1 confirmation study.
- No credentials ship. A scan of `src/`, `scripts/`, `configs/`, `prompts/`, `revision/` and `pyproject.toml` found no API-key patterns, author names, e-mail addresses or home-directory paths.
- **Before an anonymous release:** remove `.git`, `UPSTREAM_README.md` (it credits the upstream project) and the run logs under `research_data`. Then repeat the scan on the copy you release.
