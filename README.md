# DMIT 补货监控（GitHub Actions 云端版）

监控 LAX.AS3.Pro.TINY（美国洛杉矶 Premium AS3，$11.90/月）。
每 5 分钟在 GitHub 云端检查一次，有货发 Telegram 消息，每天 10:00 左右发一条“暂无补货”心跳。

## 1. 建仓库
GitHub 上新建一个空仓库（比如 dmit-monitor），私有/公开都行。

## 2. 上传文件
把这个目录里的全部文件推上去：
- monitor.py
- .github/workflows/dmit-monitor.yml

```
git init
git add .
git commit -m init
git branch -M main
git remote add origin https://github.com/<你的用户名>/dmit-monitor.git
git push -u origin main
```

## 3. 配置 Telegram 推送
1. 在 Telegram 找 @BotFather 发 /newbot，拿到 bot token。
2. 用你的账号给这个 bot 发一句 /start，然后在浏览器打开
   `https://api.telegram.org/bot<token>/getUpdates` 找到你的 chat_id。
3. 到仓库 Settings → Secrets and variables → Actions → New repository secret 添加：
   - TELEGRAM_BOT_TOKEN = <你的 token>
   - TELEGRAM_CHAT_ID   = <你的 chat_id>

## 4. 启用 Actions
仓库 Actions 页点 “I understand my workflows, go ahead and enable them”。
然后点一次 dmit-monitor → Run workflow 手动跑一次验证。

## 说明
- 新仓库默认 60 天无提交会停用定时任务，这里每次运行都会提交 state.json，所以不会停。
- GitHub 免费额度对私有仓库是 2000 分钟/月，每 5 分钟跑一次约 288 次/天，每次 1 分钟内，够用。
- 想要更快（1 分钟）只能换服务器或自建，GitHub Actions 最小间隔就是 5 分钟。
