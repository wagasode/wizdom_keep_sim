from fractions import Fraction

from wisdom_keep_sim.v1_exact import exact_v1_report, exact_v1_scenario
from wisdom_keep_sim.v1_model import V1Config, V1Scenario, load_any_config


def test_v1_exact_distributions_sum_to_one():
    config, _ = load_any_config("configs/v1.json")
    assert isinstance(config, V1Config)
    report = exact_v1_report(config)
    assert len(report) == 9
    for result in report.values():
        total = sum(
            Fraction(value["fraction"])
            for value in result["target_cards_at_end"].values()
        )
        assert total == 1


def test_v1_keep_all_non_targets_matches_v0_keep_distribution():
    config, _ = load_any_config("configs/v1.json")
    assert isinstance(config, V1Config)
    result = exact_v1_scenario(config, V1Scenario(1, 3))
    assert result["exchange_target_hit"]["fraction"] == "0/1"
    assert result["target_cards_at_end"] == {
        "0": {"fraction": "187/210", "rate": 187 / 210},
        "1": {"fraction": "34/315", "rate": 34 / 315},
        "2": {"fraction": "1/630", "rate": 1 / 630},
    }


def test_v1_exchange_hit_increases_when_more_non_targets_are_returned():
    config, _ = load_any_config("configs/v1.json")
    assert isinstance(config, V1Config)
    rates = [
        exact_v1_scenario(config, V1Scenario(1, kept))["exchange_target_hit"]["rate"]
        for kept in range(4)
    ]
    assert rates[0] > rates[1] > rates[2] > rates[3]
