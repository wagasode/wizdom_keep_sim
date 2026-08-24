from __future__ import annotations

from datetime import datetime, timezone
import platform
import shlex
from typing import Any

from . import __version__
from .v1_exact import exact_v1_report
from .v1_model import V1Config


V1_LIMITATIONS = [
    "実戦勝率または普遍的なマリガン正解を示すものではない",
    "初手に知恵が1枚以上ある条件付きモデルで、初手0枚は扱わない",
    "非知恵カードの種類や価値を区別しない",
    "対面、先後差、スペルブースト、2ターン目以降を扱わない",
    "初手知恵枚数が異なるシナリオを総合集計しない",
]


def build_v1_report(
    *,
    config: V1Config,
    config_sha256: str,
    trials: int,
    seed: int,
    revision: str,
    command: list[str],
    monte_carlo: dict[str, Any],
) -> dict[str, Any]:
    exact = exact_v1_report(config)
    differences: dict[str, Any] = {}
    for key, exact_scenario in exact.items():
        monte_carlo_scenario = monte_carlo[key]
        differences[key] = {
            "exchange_target_hit": (
                monte_carlo_scenario["exchange_target_hit"]["rate"]
                - exact_scenario["exchange_target_hit"]["rate"]
            ),
            "target_drawn_through_turn_one": (
                monte_carlo_scenario["target_drawn_through_turn_one"]["rate"]
                - exact_scenario["target_drawn_through_turn_one"]["rate"]
            ),
            "unspent_target": (
                monte_carlo_scenario["unspent_target"]["rate"]
                - exact_scenario["unspent_target"]["rate"]
            ),
            "target_cards_at_end": {
                count: (
                    monte_carlo_scenario["target_cards_at_end"][count]["rate"]
                    - values["rate"]
                )
                for count, values in exact_scenario["target_cards_at_end"].items()
            },
        }
    return {
        "schema_version": "2",
        "model_id": config.model_id,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "package_version": __version__,
        "python_version": platform.python_version(),
        "implementation_revision": revision,
        "config_sha256": config_sha256,
        "config": config.as_dict(),
        "seed": seed,
        "trials_per_scenario": trials,
        "command": shlex.join(command),
        "scenario_count": len(exact),
        "exact": exact,
        "monte_carlo": monte_carlo,
        "difference_from_exact": differences,
        "limitations": V1_LIMITATIONS,
    }
