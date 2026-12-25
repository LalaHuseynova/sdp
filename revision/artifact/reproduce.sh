#!/usr/bin/env bash
# Rebuild the principal DisScope tables from the saved run data, without any
# API call, and compare the result byte-for-byte with the shipped outputs.
#
# Run from the SAFE-Mem root:   bash revision/artifact/reproduce.sh
# Needs: the project virtualenv (.venv, from `uv sync`), the saved data
# listed in MANIFEST_data.sha256, and about 1.3 GB of reads. Takes ~1 min.
#
# Nothing in the repository is written: the scripts run in a scratch tree whose
# code and data are symlinks to the originals, and only the scratch copy of
# revision/ receives the regenerated files.
set -euo pipefail
ROOT="$(pwd)"
ART="$ROOT/revision/artifact"
PY="${PYTHON:-$ROOT/.venv/bin/python}"
[ -f "$ART/MANIFEST_data.sha256" ] || { echo "run from the SAFE-Mem root"; exit 2; }

echo "[1/3] checking code and data hashes"
shasum -a 256 -c --quiet "$ART/MANIFEST_code.sha256"
shasum -a 256 -c --quiet "$ART/MANIFEST_data.sha256"
echo "      $(wc -l < "$ART/MANIFEST_code.sha256" | tr -d ' ') code files and $(wc -l < "$ART/MANIFEST_data.sha256" | tr -d ' ') data files match"

echo "[2/3] regenerating tables in a scratch tree"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/SAFE-Mem/revision"
for d in src scripts research_data; do ln -s "$ROOT/$d" "$TMP/SAFE-Mem/$d"; done
ln -s "$ROOT/../analysis_20261220" "$TMP/analysis_20261220"
cp "$ROOT"/revision/step1_*.py "$TMP/SAFE-Mem/revision/"
cd "$TMP/SAFE-Mem"
export PYTHONHASHSEED=0 PYTHONPATH=src:scripts
"$PY" revision/step1_baselines.py     > revision/log_baselines.txt
"$PY" revision/step1_verify_tables.py > revision/log_verify.txt
"$PY" revision/step1_make_tables.py   > revision/log_tables.txt

echo "[3/3] comparing with the shipped outputs"
sed "s#  revision/#  $TMP/SAFE-Mem/revision/#" "$ART/MANIFEST_outputs.sha256" | shasum -a 256 -c
echo "OK: all outputs reproduced byte-for-byte."
