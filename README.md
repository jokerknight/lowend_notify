# LowEndTalk 评论监控脚本 (青龙面板)

这是一个为 [青龙面板](https://github.com/whyour/qinglong) 设计的 Python 脚本，用于监控 [LowEndTalk](https://lowendtalk.com/) 网站上特定用户的评论页面，并在检测到新评论时发送通知。

## ✨ 功能特性

- **自动监控**: 定时检查指定用户的评论页面。
- **状态记录**: 自动记录上次最新评论的ID，只在新评论出现时发送通知。
- **绕过防护**: 使用 `cloudscraper` 库来绕过 Cloudflare 的防火墙 (403 Forbidden 错误)。