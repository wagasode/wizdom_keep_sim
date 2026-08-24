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

