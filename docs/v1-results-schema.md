# v1結果JSON

v1結果はschema version `2`を使い、v0の結果JSONを変更しない。

共通メタデータとして、model ID、設定とSHA-256、seed、シナリオごとの試行数、生成日時、Python／package version、実装revision、実行コマンド、適用限界を保存する。

`exact`、`monte_carlo`、`difference_from_exact`は、次のscenario keyで層別する。

```text
opening_target_<初手知恵枚数>__kept_non_target_<非知恵キープ枚数>
```

各シナリオには次を保存する。

- 初手知恵枚数、非知恵キープ枚数、返却内訳。
- 交換時の知恵ヒット。
- 交換開始後から1ターン目終了までの知恵ヒット。
- 1ターン目終了時の知恵枚数分布。
- 未消化知恵の有無。
- モンテカルロでは件数、割合、Wilson 95%信頼区間、scenario seed、確認した物理ID数分布。
- 厳密値では分数と小数。

試行単位のログは保存しない。
