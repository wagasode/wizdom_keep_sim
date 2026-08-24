# v0結果JSON

結果には、モデルと実行を再現するため次を保存する。

- schema version、model ID。
- 設定値と設定ファイルのSHA-256。
- seed、方針ごとの試行数、生成日時（UTC）。
- Python version、package version、実装commit SHA。
- 実行コマンド相当。
- 厳密値の分数と小数。
- モンテカルロの件数、割合、Wilson 95%信頼区間。
- 厳密値との差。
- モデルの適用限界。

生成時刻と出力先を含む実行コマンドを除き、同じ設定、seed、試行数、実装revisionでは集計結果が一致する。

v1はシナリオ層別を追加した別schemaを使う。詳細は[`v1-results-schema.md`](v1-results-schema.md)を参照する。
