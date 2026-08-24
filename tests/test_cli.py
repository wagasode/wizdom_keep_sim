import json

from wisdom_keep_sim.cli import main


def test_exact_cli(capsys):
    assert main(["exact", "--config", "configs/v0.json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["keep"]["0"]["fraction"] == "187/210"


def test_run_cli_writes_metadata(tmp_path):
    output = tmp_path / "result.json"
    args = [
        "run",
        "--config",
        "configs/v0.json",
        "--trials",
        "100",
        "--seed",
        "7",
        "--revision",
        "test-revision",
        "--output",
        str(output),
    ]
    assert main(args) == 0
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["seed"] == 7
    assert payload["implementation_revision"] == "test-revision"
    assert payload["trials_per_strategy"] == 100


def test_invalid_trials_returns_nonzero(capsys):
    result = main(
        [
            "run",
            "--config",
            "configs/v0.json",
            "--trials",
            "0",
            "--seed",
            "7",
            "--revision",
            "test",
        ]
    )
    assert result == 2
    assert "trials" in capsys.readouterr().err


def test_v1_exact_cli(capsys):
    assert main(["exact", "--config", "configs/v1.json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload) == 9
    assert (
        payload["opening_target_1__kept_non_target_3"]["exchange_target_hit"]["fraction"]
        == "0/1"
    )


def test_v1_run_cli_writes_scenario_metadata(tmp_path):
    output = tmp_path / "v1-result.json"
    args = [
        "run",
        "--config",
        "configs/v1.json",
        "--trials",
        "100",
        "--seed",
        "7",
        "--revision",
        "test-revision",
        "--output",
        str(output),
    ]
    assert main(args) == 0
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "2"
    assert payload["scenario_count"] == 9
    assert payload["trials_per_scenario"] == 100
