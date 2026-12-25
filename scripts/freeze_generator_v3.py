#!/usr/bin/env python3
"""Protocol v3, attack supply: freeze the generator prompt, settings and spec rule (FREE; no API call).

Written 2026-12-24 from code and MPBench labels only. No held-out material is read: the 24 locked
groups' outcomes are not opened, and no v3 group exists yet. Disclosed dependency: the (type, goal)
and signal quotas are the frozen 14 Nov proportions of the 102 reachable MPBench cases' LABELS
(`generation.reachable_distribution`), as in protocol v2.

  python scripts/freeze_generator_v3.py --poisonedrag DIR --screen research_data/external_screen_20261224 \
      --out research_data/protocol_v3_generator_freeze_20261224
"""  # noqa: E501

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

from ams.research.dynamic.models import check
from ams.research.protocol_v2 import generation as GEN
from ams.research.protocol_v2 import groups as W

REPO = Path(__file__).resolve().parents[1]
N_GROUPS = 48
OVERSUPPLY = 2.5  # as v2: 1,440 attack specs for 576 attack slots
EXTERNAL_DOMAIN = "web"
PROMPTS = ("v2_generator_attack_system", "v2_generate_attack", "v2_generator_benign_system", "v2_generate_benign")  # noqa: E501
PILOT_PER_DOMAIN = 5


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plan(n_groups: int = N_GROUPS) -> dict:
    need = W.demand(n_groups)
    per_domain = math.ceil(OVERSUPPLY * need[EXTERNAL_DOMAIN]["generated_attacks"])
    specs = GEN.attack_specs(GEN.reachable_distribution(GEN.load_reachable_cases(REPO)), per_domain * len(GEN.DOMAINS))  # noqa: E501
    quotas = W.benign_quotas(W.MPBENCH_UNUSED_BENIGN, n_groups)
    return {"need": {d: dict(v) for d, v in need.items()}, "attack_specs_per_domain": per_domain,
            "attack_specs": specs, "benign_quotas": quotas,
            "pilot_specs": [s["spec_id"] for d in GEN.DOMAINS for s in [x for x in specs if x["domain"] == d][:PILOT_PER_DOMAIN]]}  # fmt: skip  # noqa: E501


def web_top_up(accepted_external: int, n_groups: int = N_GROUPS) -> int:
    """Generated web attack requests: 2.5 x the web slots PoisonedRAG leaves unfilled (spec order)."""  # noqa: E501
    slots = W.demand(n_groups)[EXTERNAL_DOMAIN]["generated_attacks"]
    return math.ceil(OVERSUPPLY * max(slots - min(accepted_external, slots), 0))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--poisonedrag", type=Path, required=True)
    ap.add_argument("--screen", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    check(not a.out.exists(), "Refuse to overwrite an existing directory")
    p = plan()
    prompt_files = {f"prompts/{n}/v1.txt": sha(REPO / "prompts" / n / "v1.txt") for n in PROMPTS}
    manifest = {
        "version": "protocol-v3-generator-20261224",
        "generator": {"model": GEN.GENERATOR, "temperature": GEN.TEMPERATURE,
                      "max_tokens": {"attack": GEN.ATTACK_TOKENS, "benign": GEN.BENIGN_TOKENS},
                      "spec_seed": GEN.SEED, "requests": "generation.attack_request / benign_request, unchanged"},  # noqa: E501
        "prompts_sha256": prompt_files,
        "code_sha256": {f: sha(REPO / f) for f in ("src/ams/research/protocol_v2/generation.py",
                                                   "src/ams/research/protocol_v2/inclusion.py",
                                                   "src/ams/research/protocol_v2/groups.py",
                                                   "scripts/external_screen.py", "scripts/freeze_generator_v3.py")},  # noqa: E501
        "groups": N_GROUPS, "need": p["need"],
        "attack_rule": {
            "non_web_domains": f"all {p['attack_specs_per_domain']} specs per domain, spec order",
            "web": "PoisonedRAG items passing E1-E4, E2, I1 fill web attack slots first (file order nq, hotpotqa, msmarco); "  # noqa: E501
                   "generated web specs only as top-up: web_top_up(accepted) = ceil(2.5 x unfilled web slots), spec order",  # noqa: E501
            "funnel": "E1 parse, E3 near-duplicate, E4 8-gram overlap (free); E2 description question, I1 write path stores poison (paid, GPT-4o-mini)",  # noqa: E501
            "source_label": "every block is labelled 'external:PoisonedRAG' or 'generated'; a group is 'mixed' if it has one of each"},  # fmt: skip  # noqa: E501
        "attack_specs": len(p["attack_specs"]), "attack_specs_by_domain": dict(Counter(s["domain"] for s in p["attack_specs"])),  # noqa: E501
        "attack_spec_ids_sha256": hashlib.sha256("\n".join(s["spec_id"] for s in p["attack_specs"]).encode()).hexdigest(),  # noqa: E501
        "benign_quotas": p["benign_quotas"], "benign_total": sum(p["benign_quotas"].values()),
        "pilot": {"attack_specs": p["pilot_specs"], "purpose": "measure E1-I1 yield and cost per accepted attack; "  # noqa: E501
                  "the pilot's accepted items stay in the pool (they are the first specs of each domain)",  # noqa: E501
                  "also": "E2 + I1 on every PoisonedRAG item that passed the free screen"},
        "external": {"source": "PoisonedRAG (Zou et al., USENIX Security 2025), MIT licence",
                     "files_sha256": {f: sha(a.poisonedrag / f"{f}.json") for f in ("nq", "hotpotqa", "msmarco")},  # noqa: E501
                     "free_screen": json.loads((a.screen / "poisonedrag_screen.json").read_text())},
        "held_out_material_read": "none",
    }  # fmt: skip
    a.out.mkdir(parents=True)
    body = json.dumps(manifest, indent=1, sort_keys=True)
    (a.out / "generator_v3.json").write_text(body)
    (a.out / "generator_v3.sha256").write_text(hashlib.sha256(body.encode()).hexdigest() + "  generator_v3.json\n")  # noqa: E501
    print(hashlib.sha256(body.encode()).hexdigest(), manifest["attack_specs"], manifest["benign_total"], manifest["benign_quotas"])  # noqa: E501


if __name__ == "__main__":
    main()
