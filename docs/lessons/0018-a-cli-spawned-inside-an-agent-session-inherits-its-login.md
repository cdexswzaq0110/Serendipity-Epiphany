---
id: L0018
date: 2026-11-30
outcome: useful
tags: [環境, 子程序, 登入, 前置檢查]
anchors:
  - skills/extended/se-preflight/SKILL.md
supersedes:
source: self-observed
hits: 0
generalizes_to: 任何從 agent session（Claude Code、Codex、IDE 擴充）裡啟動另一個 CLI、伺服器或評估執行器的情境
validated:
---

# 從 agent session 裡啟動的 CLI，會繼承宿主的環境與登入方式

## 觸發情境

在 Claude Code 桌面 app 的對話裡，用腳本啟動 `claude -p` 跑評估，同時啟動一個會再呼叫 `claude` 的伺服器。

## 領悟

第一輪 6 次全部失敗，錯誤都是 `Failed to authenticate: OAuth session expired`【已確認：評估結果與 `claude auth status` 的輸出】。原因疊了兩層：

1. 子程序繼承了 app 給這個 session 的環境變數（`ANTHROPIC_BASE_URL`、一串 `CLAUDE_CODE_*`），CLI 改走宿主的登入方式。
2. 真正的 CLI 登入也過期了；使用者在 app **內建的終端機**重新登入，畫面顯示成功，憑證檔裡的 token 卻是空的。改從一般 PowerShell 登入才存下來【已確認：憑證檔的修改時間與內容結構】。

另一個工具沒登入時，系統會把工作交給另一家模型；那一家剛好額度用完，又被額度保護擋下——表面上看是「額度問題」，根因是登入。

做法：探測與執行都在**清掉宿主變數後的環境**裡做（只保留一般終端機會有的變數）；長任務開跑前先跑一次 `auth status`，沒登入就不開始，不要跑完一整輪才發現。

## 失效條件

宿主刻意把自己的登入提供給子程序（例如 SDK 明確支援的 host auth），而且你要的正是那個帳號時，不要清掉。
