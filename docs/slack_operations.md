# Slack運用（1ワークスペース先行）

## 受信
- エンドポイント契約: `POST /slack/commands` 相当
- 必須ヘッダ:
  - `X-Slack-Signature`
  - `X-Slack-Request-Timestamp`
- 必須項目:
  - `team_id`, `channel_id`, `user_id`, `command`, `text`, `trigger_id`

## コマンド例
- 構造化:
  - `/codexops create high apps/api 署名検証付きで実装`
  - `/codexops update normal apps/web 監査ログUI改善`
- 自然文:
  - `/codexops 監査ログ一覧UIを改善。優先度normal apps/web`

## 応答
- ACK（3秒以内目標）:
  - `{ "ok": true, "accepted": true, "task_id": "..." }`
- 実行結果:
  - `POST /slack/results` 相当で処理し、チャンネルへ新規投稿

## エラーコード
- `invalid_signature`
- `unauthorized_role`
- `subscription_blocked`
- `invalid_command`
- `tenant_mismatch`

## セキュリティ
- `SLACK_SIGNING_SECRET` / `SLACK_WEBHOOK_URL` / `SLACK_ALLOWED_TEAM_ID` は環境変数のみ
- 機密値はファイル保存・コミット禁止
