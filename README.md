# flarelax-coin-farm

Flarelax 免费档刷 coins：Linkvertise 任务每次 +4 coins，5 分钟冷却一次。

## 做法
1. `GET /api/earn/lv/gen?from=buy` → 302 到 link-to.net，`r=` 是 base64 的回调地址
2. 等 95 秒（站方反绕过只查耗时，低于阈值会显示 “Anti-Bypass Triggered”）
3. `GET <回调地址>` → +4 coins

## 运行
- GitHub Actions 手动触发（`workflow_dispatch`，`rounds` 默认 10 = 约 50 分钟）
- 外腿 cron-job.org 每小时触发一次；仓库内 `schedule` 每 3 小时兜底

## Secret
- `FL_COOKIE`：console.flarelax.com 的 Cookie 头（`connect.sid=...`），会过期，过期后需重新登录刷新。

额度：20 coins = 续期 +48 小时。
