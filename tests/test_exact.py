from fractions import Fraction

from wisdom_keep_sim.exact import target_count_distribution
from wisdom_keep_sim.model import load_config


def test_exact_distributions():
    config, _ = load_config("configs/v0.json")
    keep = target_count_distribution(config, "keep")
    redraw = target_count_distribution(config, "redraw")
    assert keep == {0: Fraction(187, 210), 1: Fraction(34, 315), 2: Fraction(1, 630)}
    assert redraw == {0: Fraction(187, 216), 1: Fraction(85, 648), 2: Fraction(1, 324)}
    assert sum(keep.values()) == 1
    assert sum(redraw.values()) == 1

