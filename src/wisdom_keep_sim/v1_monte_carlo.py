from __future__ import annotations

from collections import Counter
import random
from typing import Any

from .monte_carlo import wilson_interval
from .v1_model import V1Config, V1Scenario, enumerate_v1_scenarios, simulate_v1_once


def _rate_payload(successes: int, trials: int) -> dict[str, Any]:
    low, high = wilson_interval(successes, trials)
    return {
        "count": successes,
        "rate": successes / trials,
        "wilson_95": [low, high],
    }


def run_v1_scenario(
    config: V1Config,
    scenario: V1Scenario,
    trials: int,
    seed: int,
) -> dict[str, Any]:
    if trials <= 0:
        raise ValueError("trialsは1以上である必要があります")
    rng = random.Random(seed)
    target_counts: Counter[int] = Counter()
    exchange_hit = target_drawn = unspent = 0
    non_target_seen: Counter[int] = Counter()
    target_seen: Counter[int] = Counter()

    for _ in range(trials):
        outcome = simulate_v1_once(config, scenario, rng)
        target_counts[outcome.target_cards_at_end] += 1
        exchange_hit += outcome.exchange_target_hit
        target_drawn += outcome.target_drawn_through_turn_one
        unspent += outcome.unspent_target_present
        non_target_seen[outcome.non_target_ids_seen] += 1
        target_seen[outcome.target_ids_seen] += 1

    return {
        "scenario": scenario.as_dict(),
        "trials": trials,
        "scenario_seed": seed,
        "exchange_target_hit": _rate_payload(exchange_hit, trials),
        "target_drawn_through_turn_one": _rate_payload(target_drawn, trials),
        "target_cards_at_end": {
            str(count): _rate_payload(target_counts[count], trials)
            for count in range(config.target_card_copies)
        },
        "unspent_target": _rate_payload(unspent, trials),
        "non_target_ids_seen": dict(sorted(non_target_seen.items())),
        "target_ids_seen": dict(sorted(target_seen.items())),
    }


def run_v1_simulation(config: V1Config, trials: int, seed: int) -> dict[str, Any]:
    if trials <= 0:
        raise ValueError("trialsは1以上である必要があります")
    return {
        scenario.key: run_v1_scenario(config, scenario, trials, seed + offset)
        for offset, scenario in enumerate(enumerate_v1_scenarios(config))
    }
