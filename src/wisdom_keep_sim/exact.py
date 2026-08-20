from __future__ import annotations

from fractions import Fraction
from math import comb

from .model import Config, Strategy


def target_count_distribution(config: Config, strategy: Strategy) -> dict[int, Fraction]:
    remaining_targets = config.target_card_copies - 1
    remaining_non_targets = (
        config.deck_size
        - config.target_card_copies
        - (config.opening_hand_size - config.opening_target_count)
    )
    deck_after_opening = remaining_targets + remaining_non_targets

    if strategy == "keep":
        draws = config.normal_draws + config.keep_effect_draws
        denominator = comb(deck_after_opening, draws)
        distribution: dict[int, Fraction] = {}
        for target_count in range(draws + 1):
            if target_count > remaining_targets or draws - target_count > remaining_non_targets:
                continue
            numerator = comb(remaining_targets, target_count) * comb(
                remaining_non_targets, draws - target_count
            )
            distribution[target_count] = Fraction(numerator, denominator)
        return distribution

    if strategy == "redraw":
        distribution = {0: Fraction(0), 1: Fraction(0), 2: Fraction(0)}
        for replacement_is_target, replacement_count in (
            (False, remaining_non_targets),
            (True, remaining_targets),
        ):
            if replacement_count == 0:
                continue
            replacement_probability = Fraction(replacement_count, deck_after_opening)
            targets_after_replacement = (
                remaining_targets - int(replacement_is_target) + 1
            )
            non_targets_after_replacement = (
                remaining_non_targets - int(not replacement_is_target)
            )
            normal_deck_size = targets_after_replacement + non_targets_after_replacement
            for normal_is_target, normal_count in (
                (False, non_targets_after_replacement),
                (True, targets_after_replacement),
            ):
                if normal_count == 0:
                    continue
                final_count = int(replacement_is_target) + int(normal_is_target)
                distribution[final_count] += replacement_probability * Fraction(
                    normal_count, normal_deck_size
                )
        return distribution

    raise ValueError(f"未知の方針です: {strategy}")


def exact_report(config: Config) -> dict[str, dict[str, dict[str, float | str]]]:
    result: dict[str, dict[str, dict[str, float | str]]] = {}
    for strategy in ("keep", "redraw"):
        distribution = target_count_distribution(config, strategy)
        result[strategy] = {
            str(count): {
                "fraction": f"{probability.numerator}/{probability.denominator}",
                "rate": float(probability),
            }
            for count, probability in sorted(distribution.items())
        }
    return result

