import pytest

from wisdom_keep_sim.model import Config, load_config, simulate_once


class SequenceRng:
    def __init__(self, positions):
        self.positions = iter(positions)

    def randrange(self, stop):
        position = next(self.positions)
        return stop - 1 if position == "last" else position


def test_config_and_returned_card_contract():
    config, digest = load_config("configs/v0.json")
    assert config.deck_size == 40
    assert len(digest) == 64

    # 交換では末尾の非対象カードを引き、その後の通常ドローでは
    # 山札末尾へ戻ったT0を引く。
    outcome = simulate_once(config, "redraw", SequenceRng(["last", "last"]))
    assert outcome.target_cards_at_end == 1
    assert outcome.target_ids_seen == 1
    assert outcome.non_target_ids_seen == 4


def test_invalid_config_is_rejected():
    with pytest.raises(ValueError):
        Config.from_mapping(
            {
                "schema_version": "1",
                "model_id": "bad",
                "deck_size": 40,
                "target_card_copies": 3,
                "opening_hand_size": 4,
                "opening_target_count": 2,
                "normal_draws": 1,
                "keep_effect_draws": 1,
                "redraw_play_target": False,
            }
        )
