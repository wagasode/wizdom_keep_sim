from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from math import comb
from typing import Any

from .v1_model import V1Config, V1Scenario, enumerate_v1_scenarios


def _fraction_payload(value: Fraction) -> dict[str, float | str]:
    return {
        "fraction": f"{value.numerator}/{value.denominator}",
        "rate": float(value),
    }


def exact_v1_scenario(
    config: V1Config, scenario: V1Scenario
) -> dict[str, Any]:
    exchange_draws = scenario.returned_total_count
    exchange_pool_targets = config.target_card_copies - scenario.opening_target_count
    exchange_pool_non_targets = (
        config.deck_size
        - config.target_card_copies
        - (config.opening_hand_size - scenario.opening_target_count)
    )
    exchange_pool_size = exchange_pool_targets + exchange_pool_non_targets

    target_distribution: defaultdict[int, Fraction] = defaultdict(Fraction)
    exchange_hit = Fraction(0)
    target_drawn = Fraction(0)
    denominator = comb(exchange_pool_size, exchange_draws)

    for exchange_targets in range(exchange_draws + 1):
        exchange_non_targets = exchange_draws - exchange_targets
        if (
            exchange_targets > exchange_pool_targets
            or exchange_non_targets > exchange_pool_non_targets
        ):
            continue
        exchange_probability = Fraction(
            comb(exchange_pool_targets, exchange_targets)
            * comb(exchange_pool_non_targets, exchange_non_targets),
            denominator,
        )
        if exchange_targets > 0:
            exchange_hit += exchange_probability

        targets_before_normal = (
            exchange_pool_targets
            - exchange_targets
            + scenario.returned_target_count
        )
        non_targets_before_normal = 36 - targets_before_normal
        for normal_is_target, normal_count in (
            (0, non_targets_before_normal),
            (1, targets_before_normal),
        ):
            if normal_count == 0:
                continue
            normal_probability = Fraction(normal_count, 36)
            targets_before_effect = targets_before_normal - normal_is_target
            non_targets_before_effect = 35 - targets_before_effect
            for effect_is_target, effect_count in (
                (0, non_targets_before_effect),
                (1, targets_before_effect),
            ):
                if effect_count == 0:
                    continue
                probability = (
                    exchange_probability
                    * normal_probability
                    * Fraction(effect_count, 35)
                )
                final_target_count = (
                    exchange_targets + normal_is_target + effect_is_target
                )
                target_distribution[final_target_count] += probability
                if final_target_count > 0:
                    target_drawn += probability

    distribution = {
        str(count): _fraction_payload(target_distribution[count])
        for count in range(config.target_card_copies)
    }
    return {
        "scenario": scenario.as_dict(),
        "exchange_target_hit": _fraction_payload(exchange_hit),
        "target_drawn_through_turn_one": _fraction_payload(target_drawn),
        "target_cards_at_end": distribution,
        "unspent_target": _fraction_payload(target_drawn),
    }


def exact_v1_report(config: V1Config) -> dict[str, Any]:
    return {
        scenario.key: exact_v1_scenario(config, scenario)
        for scenario in enumerate_v1_scenarios(config)
    }
