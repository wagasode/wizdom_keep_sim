from __future__ import annotations

import argparse
import json
import sys

from .exact import exact_report
from .model import load_config
from .monte_carlo import run_simulation
from .reporting import build_report, write_json


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="wisdom-keep-sim")
    commands = root.add_subparsers(dest="command", required=True)

    exact = commands.add_parser("exact", help="厳密確率を計算する")
    exact.add_argument("--config", required=True)

    run = commands.add_parser("run", help="モンテカルロを実行する")
    run.add_argument("--config", required=True)
    run.add_argument("--trials", type=int, required=True)
    run.add_argument("--seed", type=int, required=True)
    run.add_argument("--revision", required=True)
    run.add_argument("--output")
    return root


def main(argv: list[str] | None = None) -> int:
    arguments = parser().parse_args(argv)
    try:
        config, config_sha256 = load_config(arguments.config)
        if arguments.command == "exact":
            print(json.dumps(exact_report(config), ensure_ascii=False, indent=2))
            return 0

        monte_carlo = run_simulation(config, arguments.trials, arguments.seed)
        command = sys.argv if argv is None else ["wisdom-keep-sim", *argv]
        payload = build_report(
            config=config,
            config_sha256=config_sha256,
            trials=arguments.trials,
            seed=arguments.seed,
            revision=arguments.revision,
            command=command,
            monte_carlo=monte_carlo,
        )
        if arguments.output:
            write_json(arguments.output, payload)
        else:
            print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

