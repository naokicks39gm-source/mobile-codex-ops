# mobile-codex-ops

商用販売前提（マルチテナントSaaS・月額課金・監査/暗号化）での初期ワークスペースです。

## 構成
- `apps/web`: スマホ運用向けWeb UI雛形
- `apps/api`: API雛形（認証/テナント分離/課金/監査/Slack受信）
- `packages/shared`: 共有契約型・バリデーション・共通ロジック
- `inbox`: スマホから投入するタスク要求
- `templates`: タスク要求テンプレート
- `scripts`: 並列実行と統合検証スクリプト
- `tests`: 自動テスト
- `docs`: 運用・安全ガード・復旧手順

## 実行
- 全チェック: `python3 scripts/validate_workspace.py`
- 単体テスト: `python3 -m unittest discover -s tests -p 'test_*.py'`
- 並列レーン検証: `python3 scripts/run_parallel_lanes.py --source system --run-id local-check`

## Slack連携（1ワークスペース先行）
- slash command 受信契約: `apps/api/slack_api.py`
- 署名検証/コマンド解析: `packages/shared/slack_command.py`
- 結果投稿アダプタ: `packages/shared/slack_publish.py`
- 実行キュー直列化: `apps/api/slack_queue.py`

必要な環境変数:
- `SLACK_SIGNING_SECRET`
- `SLACK_ALLOWED_TEAM_ID`
- `SLACK_WEBHOOK_URL`（未設定時はdry-run投稿）

## 契約モデル
- `Tenant`: `id`, `name`, `plan`, `status`
- `User`: `id`, `tenant_id`, `email`, `role`
- `Subscription`: `tenant_id`, `plan`, `status`, `current_period_end`
- `AuditEvent`: `tenant_id`, `actor_user_id`, `action`, `resource`, `result`, `timestamp`, `hash`, `source`, `source_ref`
- `TaskRequest`: `task_id`, `requested_at`, `priority`, `action`, `target_paths`, `acceptance_criteria`, `status`
- `SlackCommandRequest`: `team_id`, `channel_id`, `user_id`, `command`, `text`, `trigger_id`, `timestamp`
- `SlackAck`: `ok`, `accepted`, `task_id`, `error_code`, `message`
- `SlackResultMessage`: `channel_id`, `text`, `task_id`, `severity`

## コミット方針
- `feat:` 新機能
- `fix:` 不具合修正
- `chore:` 雑多変更
