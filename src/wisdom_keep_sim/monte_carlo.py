from __future__ import annotations

from collections import Counter
import math
import random
from typing import Any

from .model import Config, simulate_once


def wilson_interval(successes: int, trials: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if trials <= 0:
        raise ValueError("trialsは1以上である必要があります")
    rate = successes / trials
    denominator = 1 + z * z / trials
    centre = (rate + z * z / (2 * trials)) / denominator
    margin = z * math.sqrt((rate * (1 - rate) + z * z / (4 * trials)) / trials) / denominator
    return max(0.0, centre - margin), min(1.0, centre + margin)


def run_simulation(config: Config, trials: int, seed: int) -> dict[str, Any]:
    if trials <= 0:
        raise ValueError("trialsは1以上である必要があります")
    report: dict[str, Any] = {}
    for offset, strategy in enumerate(("keep", "redraw")):
        rng = random.Random(seed + offset)
        target_counts: Counter[int] = Counter()
        playable = played = unspent = 0
        non_target_seen: Counter[int] = Counter()
        target_seen: Counter[int] = Counter()
        for _ in range(trials):
            outcome = simulate_once(config, strategy, rng)
            target_counts[outcome.target_cards_at_end] += 1
            playable += outcome.target_playable
            played += outcome.target_played
            unspent += outcome.unspent_target_present
            non_target_seen[outcome.non_target_ids_seen] += 1
            target_seen[outcome.target_ids_seen] += 1

        distribution = {}
        for count in range(config.target_card_copies):
            successes = target_counts[count]
            low, high = wilson_interval(successes, trials)
            distribution[str(count)] = {
                "count": successes,
                "rate": successes / trials,
                "wilson_95": [low, high],
            }
        report[strategy] = {
            "trials": trials,
            "target_cards_at_end": distribution,
            "target_playable_rate": playable / trials,
            "target_played_rate": played / trials,
            "unspent_target_rate": unspent / trials,
            "non_target_ids_seen": dict(sorted(non_target_seen.items())),
            "target_ids_seen": dict(sorted(target_seen.items())),
        }
    return report
