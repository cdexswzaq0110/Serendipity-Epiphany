# 領悟帳本索引

**一則一行。內容留在各自的檔案裡。**

這份索引每次召回都會被讀，長度就是成本。維護方式見 [`.claude/skills/se-epiphany`](../../.claude/skills/se-epiphany/SKILL.md)。

## 現行

| ID | 一句話 | tags | outcome | hits |
|---|---|---|---|---|
| [L0001](0001-ablation-first-run.md) | 常駐規則只會單向長大，要有機制才刪得掉 | ablation, rules, prompt | useful | 0 |
| [L0002](0002-hook-silent-failure-windows.md) | Gate 的預設失敗模式是靜默放行，要先證明它會擋 | hooks, windows, gate | useful | 1 |
| [L0003](0003-eval-harness-pitfalls.md) | 量尺自己要先被量：第一個數字通常在量工具 | eval, 量測, 方法論 | useful | 0 |
| [L0004](0004-powershell-destroys-utf8-source.md) | 不要用 PowerShell 讀寫原始碼——會不可逆毀掉非 ASCII | windows, 編碼, 工具選擇 | useful | 0 |
| [L0005](0005-your-checker-is-the-first-suspect.md) | 系統說壞了的時候，第一個嫌疑犯是你的判定條件 | 量測, 判定, 除錯 | useful | 1 |
| [L0006](0006-external-practice-lists-need-a-coverage-diff.md) | 外部最佳實踐清單，先做覆蓋度對照再決定加什麼 | 外部來源, 覆蓋度, 常駐面 | useful | 0 |
| [L0007](0007-memory-layer-needs-a-trust-boundary.md) | 記憶層是配置層，外部內容進去要有邊界不能只靠判斷 | 記憶層, 信任邊界, 污染 | useful | 0 |
| [L0008](0008-hand-written-self-description-is-the-part-that-lies.md) | 自我描述裡手寫的那一段，就是會說謊的那一段 | 自我模型, 生成, 一致性 | corrected → L0010 | 0 |
| [L0009](0009-a-prefilter-is-not-a-gate.md) | 預篩不是判定：hook 的 if 會多觸發，判定要在腳本裡再做一次 | hooks, gate, 預篩 | useful | 0 |
| [L0010](0010-a-value-nobody-cross-checked-is-the-one-that-lies.md) | 會說謊的不是手寫的那段，是沒被對照過的那段 | 自我模型, 一致性, 對照 | useful | 1 |
| [L0011](0011-no-end-marker-means-crashed-only-to-the-successor.md) | 沒有結束標記，只在接手的人眼裡才代表「掛了」 | 斷點續跑, 中斷偵測, 分散式 | useful | 0 |
| [L0012](0012-a-broken-checker-breeds-a-ritual.md) | 壞掉的檢查器會養出一個儀式：重複動作背後的信念要先驗證 | 迷信, 判定, 採礦 | useful | 0 |
| [L0013](0013-a-careful-rule-has-a-cost-only-an-ab-can-see.md) | 謹慎的規則也有代價，只有端到端對照看得到 | 端到端, 基準, 規則代價 | useful | 0 |
| [L0014](0014-one-shot-destruction-needs-a-gate-not-a-rule.md) | 一次就毀掉使用者工作的動作，要用閘擋，不能靠規則文字 | 護欄, hooks, 使用者工作 | useful | 0 |
| [L0015](0015-hook-output-cp950-on-zh-tw-windows.md) | 會被別的程式讀輸出的腳本，要自己把 stdout 設成 UTF-8 | hooks, windows, 編碼 | useful | 0 |
| [L0016](0016-branch-from-the-remote-not-the-local-clone.md) | 開分支要從遠端的預設分支開，不是從本機那份 | git, 分支, 基準, 整合 | useful | 0 |
| [L0017](0017-a-test-task-is-not-a-project.md) | 測試題不是作品：替使用者寫材料，每一條都要追到出處 | 對外材料, 出處, 證據等級 | useful | 0 |
| [L0018](0018-a-cli-spawned-inside-an-agent-session-inherits-its-login.md) | 從 agent session 裡啟動的 CLI，會繼承宿主的環境與登入方式 | 環境, 子程序, 登入 | useful | 0 |
| [L0019](0019-one-working-example-is-not-an-evaluation.md) | 一個成功的例子不是評估：先驗評分器，再量「自稱完成卻失敗」 | 評估, agent, 基準線 | useful | 0 |

跨專案的教訓在全域帳本（`python .claude/tools/lessons.py list`），目前 1 則：G0001（源自 L0005）。

## 已升級（`outcome: promoted`）

| ID | 升級到哪 | 日期 |
|---|---|---|
| — | — | — |

## 已封存

移到 `archive/`，被 `supersedes` 取代或已失效的。

| ID | 原因 | 取代者 |
|---|---|---|
| — | — | — |

---

## 統計

- 現行：19 則（其中 1 則 `corrected`：L0008，由 L0010 取代，內容保留）
- 通過 VALIDATE：1 則（L0010，2026-09-23 第一次被實際用上並抓到錯）
- 距離下次回顧：1 則（滿 20 則觸發）
- `no-trigger`（沒填失效條件）：0 則
