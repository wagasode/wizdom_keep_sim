from wisdom_keep_sim.v1_model import V1Config, load_any_config
from wisdom_keep_sim.v1_monte_carlo import run_v1_simulation


def test_v1_fixed_seed_is_reproducible():
    config, _ = load_any_config("configs/v1.json")
    assert isinstance(config, V1Config)
    first = run_v1_simulation(config, trials=1000, seed=20260824)
    second = run_v1_simulation(config, trials=1000, seed=20260824)
    assert first == second
    assert len(first) == 9
    assert first["opening_target_1__kept_non_target_3"]["exchange_target_hit"]["count"] == 0
