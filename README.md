# wizdom_keep_sim

知恵の光をkeepする場合とredrawする場合を、公開可能な最小モデルで比較するPythonシミュレーターです。

repo名は`wizdom_keep_sim`ですが、Python package名とCLI名には正しい綴りの`wisdom`を使用します。

## 重要な限界

この結果は実戦勝率または普遍的なマリガン正解を示しません。v0は、40枚デッキの初手4枚に対象カードがちょうど1枚ある条件で、1ターン目終了時までだけを比較します。対面、先後差、カードごとの価値、スペルブースト、2ターン目以降は扱いません。

詳細は[`docs/spec.md`](docs/spec.md)を参照してください。

## 必要環境

- Python 3.11以上

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
```

## 厳密計算

```bash
python -m wisdom_keep_sim exact --config configs/v0.json
```

## モンテカルロ

小試行：

```bash
python -m wisdom_keep_sim run \
  --config configs/v0.json \
  --trials 10000 \
  --seed 20260820 \
  --revision local \
  --output /tmp/wisdom-keep-small.json
```

100万回のbaseline：

```bash
python -m wisdom_keep_sim run \
  --config configs/v0.json \
  --trials 1000000 \
  --seed 20260820 \
  --revision <code-commit-sha> \
  --output results/v0/baseline.json
```

## テスト

```bash
python -m pytest
```

通常CIでは100万回を毎回実行しません。固定seedの小試行、厳密値、状態遷移、CLIを検証します。

## 結果の再現性

結果JSONには設定、設定SHA-256、seed、試行数、Python／package version、実装revision、厳密値、モンテカルロ値、Wilson 95%信頼区間、適用限界を保存します。試行単位の巨大ログはGit管理しません。

