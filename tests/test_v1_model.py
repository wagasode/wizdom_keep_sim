import random

from wisdom_keep_sim.v1_model import (
    V1Config,
    V1Scenario,
    enumerate_v1_scenarios,
    load_any_config,
    simulate_v1_once,
)


class SequenceRng:
    def __init__(self, positions):
        self.positions = iter(positions)

    def randrange(self, stop):
        position = next(self.positions)
        return stop - 1 if position == "last" else position


def test_v1_config_enumerates_only_nine_valid_scenarios():
    config, digest = load_any_config("configs/v1.json")
    assert isinstance(config, V1Config)
    assert len(digest) == 64
    scenarios = enumerate_v1_scenarios(config)
    assert [(s.opening_target_count, s.kept_non_target_count) for s in scenarios] == [
        (1, 0),
        (1, 1),
        (1, 2),
        (1, 3),
        (2, 0),
        (2, 1),
        (2, 2),
        (3, 0),
        (3, 1),
    ]


def test_v1_scenario_counts_returned_cards():
    scenario = V1Scenario(opening_target_count=2, kept_non_target_count=1)
    assert scenario.returned_target_count == 1
    assert scenario.returned_non_target_count == 1
    assert scenario.returned_total_count == 2


def test_v1_returned_targets_are_excluded_from_exchange():
    config, _ = load_any_config("configs/v1.json")
    assert isinstance(config, V1Config)
    scenario = V1Scenario(opening_target_count=3, kept_non_target_count=1)

    # 初手はT0,T1,T2,N0。T1,T2を返すが、交換プールには非知恵しかない。
    # 交換後にT1,T2が山札へ戻り、通常・効果ドローでは末尾から引き得る。
    outcome = simulate_v1_once(
        config, scenario, SequenceRng([0, 0, "last", "last"])
    )
    assert outcome.exchange_target_hit is False
    assert outcome.target_drawn_through_turn_one is True
    assert outcome.target_cards_at_end == 2
    assert outcome.target_ids_seen == 3


def test_v1_fixed_seed_is_reproducible_for_one_scenario():
    config, _ = load_any_config("configs/v1.json")
    assert isinstance(config, V1Config)
    scenario = V1Scenario(opening_target_count=1, kept_non_target_count=0)
    first = simulate_v1_once(config, scenario, random.Random(7))
    second = simulate_v1_once(config, scenario, random.Random(7))
    assert first == second
