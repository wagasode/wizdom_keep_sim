from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import random
from typing import Any, Literal

Strategy = Literal["keep", "redraw"]


@dataclass(frozen=True)
class Config:
    schema_version: str
    model_id: str
    deck_size: int
    target_card_copies: int
    opening_hand_size: int
    opening_target_count: int
    normal_draws: int
    keep_effect_draws: int
    redraw_play_target: bool

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> "Config":
        try:
            config = cls(**data)
        except TypeError as exc:
            raise ValueError(f"設定項目が不正です: {exc}") from exc
        config.validate()
        return config

    def validate(self) -> None:
        if self.deck_size <= 0:
            raise ValueError("deck_sizeは1以上である必要があります")
        if not 0 < self.target_card_copies < self.deck_size:
            raise ValueError("target_card_copiesは1以上deck_size未満である必要があります")
        if not 0 < self.opening_hand_size < self.deck_size:
            raise ValueError("opening_hand_sizeは1以上deck_size未満である必要があります")
        if self.opening_target_count != 1:
            raise ValueError("v0はopening_target_count=1だけを扱います")
        if self.opening_target_count > self.target_card_copies:
            raise ValueError("初手の対象カード枚数が採用枚数を超えています")
        if self.opening_hand_size - self.opening_target_count > self.deck_size - self.target_card_copies:
            raise ValueError("初手の非対象カード枚数をデッキから用意できません")
        if self.normal_draws != 1 or self.keep_effect_draws != 1:
            raise ValueError("v0はnormal_draws=1かつkeep_effect_draws=1だけを扱います")
        if self.redraw_play_target:
            raise ValueError("v0はredraw側で対象カードをプレイしません")

    def as_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "model_id": self.model_id,
            "deck_size": self.deck_size,
            "target_card_copies": self.target_card_copies,
            "opening_hand_size": self.opening_hand_size,
            "opening_target_count": self.opening_target_count,
            "normal_draws": self.normal_draws,
            "keep_effect_draws": self.keep_effect_draws,
            "redraw_play_target": self.redraw_play_target,
        }


@dataclass(frozen=True)
class Outcome:
    target_cards_at_end: int
    target_playable: bool
    target_played: bool
    unspent_target_present: bool
    non_target_ids_seen: int
    target_ids_seen: int


def load_config(path: str | Path) -> tuple[Config, str]:
    config_path = Path(path)
    raw = config_path.read_bytes()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON設定を読み込めません: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("設定の最上位はJSON objectである必要があります")
    return Config.from_mapping(data), hashlib.sha256(raw).hexdigest()


def initial_state(config: Config) -> tuple[list[str], list[str], str, set[str]]:
    targets = [f"T{i}" for i in range(config.target_card_copies)]
    non_targets = [f"N{i}" for i in range(config.deck_size - config.target_card_copies)]
    held_target = targets[0]
    held_non_targets = non_targets[: config.opening_hand_size - 1]
    deck = targets[1:] + non_targets[config.opening_hand_size - 1 :]
    seen = {held_target, *held_non_targets}
    return deck, held_non_targets, held_target, seen


def simulate_once(config: Config, strategy: Strategy, rng: random.Random) -> Outcome:
    deck, held_non_targets, held_target, seen = initial_state(config)
    hand = [held_target, *held_non_targets]

    if strategy == "keep":
        normal = deck.pop(rng.randrange(len(deck)))
        hand.append(normal)
        seen.add(normal)
        hand.remove(held_target)
        effect = deck.pop(rng.randrange(len(deck)))
        hand.append(effect)
        seen.add(effect)
        played = True
        playable = True
    elif strategy == "redraw":
        hand.remove(held_target)
        replacement = deck.pop(rng.randrange(len(deck)))
        hand.append(replacement)
        seen.add(replacement)
        deck.append(held_target)
        normal = deck.pop(rng.randrange(len(deck)))
        hand.append(normal)
        seen.add(normal)
        played = False
        playable = any(card.startswith("T") for card in hand)
    else:
        raise ValueError(f"未知の方針です: {strategy}")

    target_count = sum(card.startswith("T") for card in hand)
    return Outcome(
        target_cards_at_end=target_count,
        target_playable=playable,
        target_played=played,
        unspent_target_present=target_count > 0,
        non_target_ids_seen=sum(card.startswith("N") for card in seen),
        target_ids_seen=sum(card.startswith("T") for card in seen),
    )

