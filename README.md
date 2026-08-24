# wizdom_keep_sim

知恵の光のマリガン方針を、公開可能な条件付きモデルで比較するPythonシミュレーターです。

repo名は`wizdom_keep_sim`ですが、Python package名とCLI名には正しい綴りの`wisdom`を使用します。

## 重要な限界

この結果は実戦勝率または普遍的なマリガン正解を示しません。v0とv1はいずれも、定義した初手条件から1ターン目終了時までだけを比較します。対面、先後差、非知恵カードごとの価値、スペルブースト、2ターン目以降は扱いません。

詳細は[`docs/spec.md`](docs/spec.md)と[`docs/v1-spec.md`](docs/v1-spec.md)を参照してください。

## モデル

- v0：初手に知恵がちょうど1枚あり、非知恵3枚をすべてキープする条件で、知恵のkeep／redrawを比較する。
- v1：初手に知恵が1〜3枚ある条件で、知恵1枚だけをキープする。非知恵を0〜3枚キープする有効な9シナリオを個別に比較する。

v1では初手0枚を扱わず、初手知恵枚数が異なるシナリオを総合集計しません。4種類の非知恵キープ枚数を直接比較する場合は、初手知恵1枚の4シナリオを使用します。

## 必要環境

- Python 3.11以上

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
```

## 厳密計算

v0：

```bash
python -m wisdom_keep_sim exact --config configs/v0.json
```

v1：

```bash
python -m wisdom_keep_sim exact --config configs/v1.json
```

## モンテカルロ

v0小試行：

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

v1小試行：

```bash
python -m wisdom_keep_sim run \
  --config configs/v1.json \
  --trials 10000 \
  --seed 20260824 \
  --revision local \
  --output /tmp/wisdom-v1-small.json
```

v1の`trials`は9シナリオそれぞれの試行数です。baselineは[`results/v1/README.md`](results/v1/README.md)から確認できます。

## テスト

```bash
python -m pytest
```

通常CIでは100万回を毎回実行しません。固定seedの小試行、厳密値、状態遷移、CLIを検証します。

## 結果の再現性

結果JSONには設定、設定SHA-256、seed、試行数、Python／package version、実装revision、厳密値、モンテカルロ値、Wilson 95%信頼区間、適用限界を保存します。試行単位の巨大ログはGit管理しません。
