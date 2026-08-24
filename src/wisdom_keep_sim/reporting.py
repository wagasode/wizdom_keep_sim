from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import shlex
from typing import Any

from . import __version__
from .exact import exact_report
from .model import Config


LIMITATIONS = [
    "実戦勝率または普遍的なマリガン正解を示すものではない",
    "対面、先後差、スペルブースト、2ターン目以降を扱わない",
    "初手に対象カードがちょうど1枚ある条件付きモデルである",
]


def build_report(
    *,
    config: Config,
    config_sha256: str,
    trials: int,
    seed: int,
    revision: str,
    command: list[str],
    monte_carlo: dict[str, Any],
) -> dict[str, Any]:
    exact = exact_report(config)
    differences: dict[str, dict[str, float]] = {}
    for strategy in ("keep", "redraw"):
        differences[strategy] = {
            count: monte_carlo[strategy]["target_cards_at_end"][count]["rate"]
            - values["rate"]
            for count, values in exact[strategy].items()
        }
    return {
        "schema_version": "1",
        "model_id": config.model_id,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "package_version": __version__,
        "python_version": platform.python_version(),
        "implementation_revision": revision,
        "config_sha256": config_sha256,
        "config": config.as_dict(),
        "seed": seed,
        "trials_per_strategy": trials,
        "command": shlex.join(command),
        "exact": exact,
        "monte_carlo": monte_carlo,
        "difference_from_exact": differences,
        "limitations": LIMITATIONS,
    }


def write_json(path: str | Path, payload: dict[str, Any]) -> None:
    output_path = Path(path)
    if output_path.exists() and output_path.is_dir():
        raise ValueError("出力先にディレクトリは指定できません")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

