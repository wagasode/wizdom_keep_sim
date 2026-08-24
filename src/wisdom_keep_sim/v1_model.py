from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import random
from typing import Any

from .model import Config, load_config


@dataclass(frozen=True)
class V1Config:
    schema_version: str
    model_id: str
    deck_size: int
    target_card_copies: int
    opening_hand_size: int
    opening_target_counts: tuple[int, ...]
    kept_target_count: int
    kept_non_target_counts: tuple[int, ...]
    normal_draws: int
    keep_effect_draws: int

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> "V1Config":
        normalized = dict(data)
        for key in ("opening_target_counts", "kept_non_target_counts"):
            value = normalized.get(key)
            if isinstance(value, list):
                normalized[key] = tuple(value)
        try:
            config = cls(**normalized)
        except TypeError as exc:
            raise ValueError(f"v1設定項目が不正です: {exc}") from exc
        config.validate()
        return config

    def validate(self) -> None:
        if self.model_id != "wisdom-keep-v1":
            raise ValueError("v1のmodel_idはwisdom-keep-v1である必要があります")
        if self.deck_size != 40 or self.target_card_copies != 3:
            raise ValueError("v1は40枚デッキ、知恵3枚だけを扱います")
        if self.opening_hand_size != 4:
            raise ValueError("v1は初手4枚だけを扱います")
        if self.opening_target_counts != (1, 2, 3):
            raise ValueError("v1は初手の知恵1〜3枚を個別に扱います")
        if self.kept_target_count != 1:
            raise ValueError("v1は知恵をちょうど1枚キープします")
        if self.kept_non_target_counts != (0, 1, 2, 3):
            raise ValueError("v1は非知恵キープ0〜3枚を比較します")
        if self.normal_draws != 1 or self.keep_effect_draws != 1:
            raise ValueError("v1は通常ドロー1回、知恵の効果ドロー1回だけを扱います")

    def as_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "model_id": self.model_id,
            "deck_size": self.deck_size,
            "target_card_copies": self.target_card_copies,
            "opening_hand_size": self.opening_hand_size,
            "opening_target_counts": list(self.opening_target_counts),
            "kept_target_count": self.kept_target_count,
            "kept_non_target_counts": list(self.kept_non_target_counts),
            "normal_draws": self.normal_draws,
            "keep_effect_draws": self.keep_effect_draws,
        }


@dataclass(frozen=True, order=True)
class V1Scenario:
    opening_target_count: int
    kept_non_target_count: int

    @property
    def key(self) -> str:
        return (
            f"opening_target_{self.opening_target_count}__"
            f"kept_non_target_{self.kept_non_target_count}"
        )

    @property
    def returned_target_count(self) -> int:
        return self.opening_target_count - 1

    @property
    def returned_non_target_count(self) -> int:
        return 4 - self.opening_target_count - self.kept_non_target_count

    @property
    def returned_total_count(self) -> int:
        return self.returned_target_count + self.returned_non_target_count

    def as_dict(self) -> dict[str, int]:
        return {
            "opening_target_count": self.opening_target_count,
            "kept_non_target_count": self.kept_non_target_count,
            "returned_target_count": self.returned_target_count,
            "returned_non_target_count": self.returned_non_target_count,
            "returned_total_count": self.returned_total_count,
        }


@dataclass(frozen=True)
class V1Outcome:
    target_cards_at_end: int
    exchange_target_hit: bool
    target_drawn_through_turn_one: bool
    unspent_target_present: bool
    non_target_ids_seen: int
    target_ids_seen: int


def load_any_config(path: str | Path) -> tuple[Config | V1Config, str]:
    config_path = Path(path)
    raw = config_path.read_bytes()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON設定を読み込めません: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("設定の最上位はJSON objectである必要があります")
    if data.get("model_id") == "wisdom-keep-v1":
        return V1Config.from_mapping(data), hashlib.sha256(raw).hexdigest()
    return load_config(config_path)


def enumerate_v1_scenarios(config: V1Config) -> tuple[V1Scenario, ...]:
    scenarios = []
    for opening_target_count in config.opening_target_counts:
        available_non_targets = config.opening_hand_size - opening_target_count
        for kept_non_target_count in config.kept_non_target_counts:
            if kept_non_target_count <= available_non_targets:
                scenarios.append(
                    V1Scenario(opening_target_count, kept_non_target_count)
                )
    return tuple(scenarios)


def _draw_random(deck: list[str], rng: random.Random) -> str:
    return deck.pop(rng.randrange(len(deck)))


def simulate_v1_once(
    config: V1Config, scenario: V1Scenario, rng: random.Random
) -> V1Outcome:
    targets = [f"T{i}" for i in range(config.target_card_copies)]
    non_targets = [f"N{i}" for i in range(config.deck_size - config.target_card_copies)]
    opening_targets = targets[: scenario.opening_target_count]
    opening_non_targets = non_targets[
        : config.opening_hand_size - scenario.opening_target_count
    ]
    deck = (
        targets[scenario.opening_target_count :]
        + non_targets[config.opening_hand_size - scenario.opening_target_count :]
    )

    held_target = opening_targets[0]
    kept_non_targets = opening_non_targets[: scenario.kept_non_target_count]
    returned = [
        *opening_targets[1:],
        *opening_non_targets[scenario.kept_non_target_count :],
    ]
    hand = [held_target, *kept_non_targets]
    seen = {*opening_targets, *opening_non_targets}

    exchange_cards = []
    for _ in returned:
        card = _draw_random(deck, rng)
        exchange_cards.append(card)
        hand.append(card)
        seen.add(card)
    exchange_target_hit = any(card.startswith("T") for card in exchange_cards)

    deck.extend(returned)
    normal = _draw_random(deck, rng)
    hand.append(normal)
    seen.add(normal)

    hand.remove(held_target)
    effect = _draw_random(deck, rng)
    hand.append(effect)
    seen.add(effect)

    target_count = sum(card.startswith("T") for card in hand)
    target_drawn = exchange_target_hit or normal.startswith("T") or effect.startswith("T")
    return V1Outcome(
        target_cards_at_end=target_count,
        exchange_target_hit=exchange_target_hit,
        target_drawn_through_turn_one=target_drawn,
        unspent_target_present=target_count > 0,
        non_target_ids_seen=sum(card.startswith("N") for card in seen),
        target_ids_seen=sum(card.startswith("T") for card in seen),
    )
