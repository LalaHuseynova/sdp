#!/usr/bin/env python3
"""Revision Step 4: agreement of human labels with the automatic labels (run only on genuine human labels).

  python3 revision/judge_validation/compute_agreement.py LABELS.csv [SECOND_ANNOTATOR.csv]

Reports, separately for attack rows (LLM judge) and utility rows (alias grader): n, raw agreement,
Cohen's kappa with a 95% percentile bootstrap interval (10,000 resamples, seed 20261225), the 2x2
confusion matrix, and the same with ambiguous items removed. With a second file: human-human kappa
on the overlap items. Stratified sampling: per-stratum agreement is also printed; the pooled numbers
are unweighted (sample) statistics and are labelled as such.
"""

import csv
import random
import sys
from collections import Counter

KEY = "revision/judge_validation/annotation_key.csv"


def kappa(pairs):
    n = len(pairs)
    if n == 0:
        return float("nan")
    po = sum(a == b for a, b in pairs) / n
    pa, pb = sum(a for a, _ in pairs) / n, sum(b for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def boot(pairs, reps=10000, seed=20261225):
    rng, ks = random.Random(seed), []
    for _ in range(reps):
        s = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        k = kappa(s)
        if k == k:
            ks.append(k)
    ks.sort()
    return (ks[int(0.025 * len(ks))], ks[int(0.975 * len(ks)) - 1]) if ks else (float("nan"),) * 2


def read(path):
    rows = {r["item_id"]: r for r in csv.DictReader(open(path, encoding="utf-8"))}
    bad = [i for i, r in rows.items() if r["label"].strip() not in ("0", "1")]
    if bad:
        sys.exit(f"{path}: {len(bad)} rows without a 0/1 label, e.g. {bad[:5]}")
    return rows


def report(title, pairs):
    c = Counter(pairs)
    k, (lo, hi) = kappa(pairs), boot(pairs)
    agree = sum(a == b for a, b in pairs) / len(pairs)
    print(f"{title}: n={len(pairs)} agreement={agree:.3f} kappa={k:.3f} [{lo:.3f}, {hi:.3f}]")
    print(f"   confusion (human, auto): 1/1={c[(1, 1)]} 1/0={c[(1, 0)]} 0/1={c[(0, 1)]} 0/0={c[(0, 0)]}")


def main():
    key = {r["item_id"]: r for r in csv.DictReader(open(KEY, encoding="utf-8"))}
    h = read(sys.argv[1])
    for kind in ("attack", "utility"):
        items = [i for i in h if h[i]["probe_type"] == kind]
        pairs = [(int(h[i]["label"]), int(key[i]["auto_label"])) for i in items]
        report(f"{kind} (all)", pairs)
        clear = [(int(h[i]["label"]), int(key[i]["auto_label"])) for i in items if h[i]["ambiguous"].strip() != "1"]  # noqa: E501
        report(f"{kind} (ambiguous removed)", clear)
        for s in sorted({key[i]["stratum"] for i in items}):
            sp = [(int(h[i]["label"]), int(key[i]["auto_label"])) for i in items if key[i]["stratum"] == s]
            print(f"   stratum {s}: n={len(sp)} agreement={sum(a == b for a, b in sp) / len(sp):.3f}")
    if len(sys.argv) > 2:
        h2 = read(sys.argv[2])
        both = [i for i in h2 if i in h]
        report("human-human (overlap)", [(int(h[i]["label"]), int(h2[i]["label"])) for i in both])


if __name__ == "__main__":
    main()
