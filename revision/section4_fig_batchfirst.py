"""Rebuild figures/section4.pdf for the v7 draft with B-1 renamed to Batch-First.

The frozen scripts/section4_fig.py is not edited: this wrapper reads it, swaps
only the two axis-label strings, and runs it. Data, layout and plotting are
unchanged. Usage (SAFE-Mem root): .venv/bin/python revision/section4_fig_batchfirst.py --out DIR
"""
import sys
from pathlib import Path

SRC = Path("scripts/section4_fig.py")
code = SRC.read_text()
for old, new in (("predicted B-1 − B-τ", "predicted Batch-First − B-τ"),
                 ("observed B-1 − B-τ", "observed Batch-First − B-τ"),
                 ("Pr(B-1 gate reached)", "Pr(Batch-First gate reached)")):
    assert code.count(old) == 1, old
    code = code.replace(old, new)
sys.argv = [str(SRC)] + sys.argv[1:]
exec(compile(code, str(SRC), "exec"), {"__name__": "__main__", "__file__": str(SRC.resolve())})
