# 並列実行オーケストレーション

## レーン定義
- lane-a-web: `apps/web` のUI変更
- lane-b-api: `apps/api` のAPI契約変更
- lane-c-shared: `packages/shared` の型/バリデーション変更
- lane-d-audit-billing: 監査/課金制御の更新

## ルール
- 依存がなければレーンを同時実行
- すべてのレーン成果物が揃った場合のみ統合ゲート通過
- 失敗レーンは個別再試行（全体巻き戻しを避ける）

## 実行ログ
- `logs/YYYY-MM-DD.ndjson` にイベント追記
- `runs/<run_id>/` に成果物JSONと `integration_gate.json`
