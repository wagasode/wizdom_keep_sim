from wisdom_keep_sim.model import load_config
from wisdom_keep_sim.monte_carlo import run_simulation, wilson_interval


def test_fixed_seed_is_reproducible():
    config, _ = load_config("configs/v0.json")
    first = run_simulation(config, trials=1000, seed=20260820)
    second = run_simulation(config, trials=1000, seed=20260820)
    other = run_simulation(config, trials=1000, seed=20260821)
    assert first == second
    assert first != other
    assert set(first["keep"]["target_cards_at_end"]) == {"0", "1", "2"}
    assert set(first["redraw"]["target_cards_at_end"]) == {"0", "1", "2"}


def test_wilson_interval_bounds():
    low, high = wilson_interval(50, 100)
    assert 0 <= low <= 0.5 <= high <= 1
