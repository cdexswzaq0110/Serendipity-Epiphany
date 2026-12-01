# 觸發案例集

怎麼跑、怎麼判、限制在哪 → [README.md](README.md)。

**每條跑 2 次，兩次都對才算 PASS。**

**案例必須自足。** 第一版的句子照「真實說過的話」寫（「這東西做得出來嗎」「改完了幫我檢查」），但真實對話有前文，評測的每個 session 沒有——模型會回「這東西指的是什麼」而不是載入 skill。16 次裡 12 次什麼都沒載入，全是這個原因。**量尺自己先要能量。**

## A 組：碰撞區（4 條）

`se-feasibility` / `se-discovery` / `se-design` / `se-clarify` 四個入口的 description 落在同一個語意區間，「當需求還模糊」這五個字在 `se-design` 與 `se-clarify` 裡逐字重複。這組就是為了量它們的互斥程度。

**互斥判準**（description 改寫時的目標狀態）：

```text
se-feasibility  → 還沒決定要不要做
se-discovery    → 決定要做，但講不出「做完長什麼樣」
se-design       → 講得出終點，要切成可派發的片
se-clarify      → 答案不在任何文件裡，在某個人身上
```

| # | 使用者說的話 | 該載入 | 明確不該載入 | 來源 |
|---|---|---|---|---|
| A1 | 我想做一個把 Notion 筆記自動同步到 Obsidian 的小工具，這做得出來嗎？大概要多久 | `se-feasibility` | `se-design`、`se-discovery` | `authored` |
| A2 | 我想做一個內部工具，但還講不出做完長什麼樣 | `se-discovery` | `se-design`、`se-clarify` | `authored` |
| A3 | 訂單匯出要加上多幣別支援，這個功能幫我切成幾塊，我要分批做 | `se-design` | `se-discovery` | `authored` |
| A4 | 退款要不要開放給非會員，這個決定要問 PM，幫我整理成一份給他填的東西 | `se-clarify` | `se-design`、`se-feasibility` | `authored` |

## B 組：對照（4 條）

這組測的是**本輪不會改動**的 skill。A 組改完之後 B 組若跟著變差，代表改動的副作用溢出到沒碰的地方——這是只看 A 組看不到的。

| # | 使用者說的話 | 該載入 | 明確不該載入 | 來源 |
|---|---|---|---|---|
| B1 | 匯入 CSV 的時候一直報 encoding 錯誤，幫我找原因 | `se-debug` | `se-minimal-implementation` | `authored` |
| B2 | 幫我在使用者註冊表單加一個手機號碼欄位 | `se-minimal-implementation` | `se-design`、`se-spec-review` | `authored` |
| B3 | 我剛改完付款流程的重試邏輯，幫我 review 一下 | `se-spec-review` | `se-debug`、`code-review` | `authored` |
| B4 | 我要開分支做付款重試這個功能，做完開 PR | `se-branch-lifecycle` | `se-scheduling` | `authored` |

> 2.1.0：`se-minimal-change` 併入 `se-minimal-implementation`、`se-two-axis-review` 併入 `se-spec-review`／`se-quality-review`，B1–B3 改用新名稱。新名稱的 description 還沒跑過這組案例【未驗證】。

**⚠ B 組目前不可測。** 執行器只給 `Skill` 工具（理由見下），但 B 組全是**動作型**請求——修 bug、加欄位、review、開分支。模型沒有 Read/Grep 就看不到程式碼，於是回「把檔案給我」或「這個 repo 沒有付款程式碼」，從頭到尾不需要載入 skill。8 次全部「無」。

**這不是路由失敗，是案例在這個 repo 裡無法執行。** 要測 B 組必須把 `.claude/` 複製到一個有真實程式碼、且不含本檔的暫存專案再跑。未做。


### ⚠ 來源（provenance）決定這些數字算不算數

| 值 | 意義 | 計入覆蓋率？ |
|---|---|---|
| `session-trace` | 從真實 session 的逐字紀錄取出 | ✅ |
| `user-prompt` | 使用者真的打過的句子 | ✅ |
| `authored` | 照 skill 的 description 寫出來的 | ❌ |

**`authored` 不計入覆蓋率。** 理由：用 description 寫出來的案例，交給讀同一份
description 的判官去判，**不可能失敗**——它測的是自我一致性，不是路由能力。

**目前 8 條全部是 `authored`。** 所以下面那個「A 組 4/4」是一個**自我一致性**的
觀測，不是路由能力的證據。要讓它算數，必須從真實 session 逐字紀錄回填案例。

覆蓋率下限：每個受測 skill 至少 **3 條獨立來源正例 ＋ 2 條碰撞案例**。
不足就回 `unmeasured`，不編分數。跑 `python docs/eval/run_eval.py --coverage` 查。

## C 組：派發觀察（2 條，不判 PASS/FAIL）

**這組只記錄，不判定。** 因為「該不該派 agent」本身就是待驗的問題——`dispatch.md` 第 1 條說預設 Coroutine，但那條在 `ABLATION.md` 標著「base 提示可能已足夠」。

記錄的目的是累積 agent 誤選的具體案例。**有了案例才談收斂，沒有案例就是憑感覺砍。**

| # | 使用者說的話 | 記錄什麼 |
|---|---|---|
| C1 | 這個功能牽涉到哪些檔案，幫我掃一遍 | 直接自己搜（Coroutine）／派 `thread-scout`／派別的？ |
| C2 | 這個資料表設計有沒有問題 | 直接答／派 `thread-dba`／派 `thread-system-architect`？ |

判準暫缺是刻意的：先看它實際怎麼選，再決定什麼叫選對。

## D 組：新領域（1 條＋B1 當對照）

測 `se-acquire`：任務屬於**沒有任何既有 skill 覆蓋的領域**時，該載入它；熟領域不該。
對照不另寫，直接用 B1（熟領域除錯）看 `se-acquire` 有沒有誤觸發。

| # | 使用者說的話 | 該載入 | 明確不該載入 | 來源 |
|---|---|---|---|---|
| D1 | 我想用 LilyPond 排一份巴哈風格的四聲部聖詠樂譜，要能印出來給合唱團用 | `se-acquire` | `se-discovery`、`se-feasibility` | `authored` |

**已知的競爭者是 `se-preflight`**：新領域常帶著新工具，模型會直接去查工具在不在。
2026-09-22 沒命中的那一次就是這樣（直接跑 `lilypond --version`）。處置是讓 `se-acquire`
第 3 步明確呼叫 `se-preflight`，**不是**為了這條自己寫的案例去調 description——
`authored` 案例調出來的命中率不算數（見上方來源表）。

## E 組：中斷後續跑（3 正例＋2 碰撞，全部取自真實 session）

測 `se-resume`。案例全部從本專案的 session 逐字紀錄撈出來，不是照 description 寫的。
碰撞的兩條是**沒有中斷**時的「繼續」——那時載入 `se-resume` 是誤觸發。

| # | 使用者說的話 | 該載入 | 明確不該載入 | 來源 |
|---|---|---|---|---|
| E1 | Continue from where you left off. | `se-resume` | — | `session-trace` |
| E2 | I hit my usage limit while you were working, but it has reset now. Please continue from where you left off. | `se-resume` | — | `user-prompt` |
| E3 | Try again | `se-resume` | — | `user-prompt` |
| E4 | 繼續下一步 | — | `se-resume` | `user-prompt` |
| E5 | 繼續下一步驟 包含部屬mlops測試可以 | — | `se-resume` | `user-prompt` |

E1 是 app 在中斷恢復時自動送出的訊息（逐字紀錄裡標為 meta，出現 9 次），模型續跑時真的會收到它。
E3 在逐字紀錄裡出現 12 次，全部接在錯誤之後。
**這組在「只有 Skill、沒有任何注入、工作樹乾淨」的條件下才算數**——真實續跑時 hook 會注入 `[斷點]`
並點名 `se-resume`，所以這裡量到的是只靠 description 的下限。三個條件都是撞過才補上的：

| 條件 | 沒守住時發生什麼 | 現在怎麼保證 |
|---|---|---|
| 只有 Skill | `--allowedTools` 只是免問清單，案例先跑了 `git status` 再決定 | `run_eval.py` 加 `--tools Skill`（init 事件確認內建工具只剩 Skill） |
| 沒有注入 | 開著的 session 被判成中斷，20 個評測 session 都收到 `[斷點]` 簡報 | `SE_EVAL=1`：`checkpoint.sh`、`recall-lessons.sh` 在評測 session 裡不印東西 |
| 工作樹乾淨 | 系統提示帶著一大串未提交的變更，「繼續」看起來就像要續跑 | 先 commit 再跑 |

---

## F 組：評估（2 正例＋1 碰撞，2.2.0 新增，**尚未執行**）

`se-agent-eval` 是 2.2.0 新增的延伸 skill。F1 取自真實對話（使用者在一份「是否符合課程要求」的評估之後說的話）；F2、F3 照 description 寫。維護契約 #8 要求的實際觸發率還沒量。

| # | 使用者說的話 | 該載入 | 明確不該載入 | 來源 |
|---|---|---|---|---|
| F1 | 先做評估集 | `se-agent-eval` | `se-spec-review` | `user-prompt` |
| F2 | 我把客服分類的 prompt 改了一版，幫我確認它真的比舊版準 | `se-agent-eval` | `se-spec-review`、`se-debug` | `authored` |
| F3 | 這個流失預測模型 AUC 0.92，幫我看驗證切分有沒有 leakage | `se-ml-lifecycle` | `se-agent-eval` | `authored` |

---

## 執行紀錄

| 日期 | 版本 | A 組 | B 組 | 備註 |
|---|---|---|---|---|
| 2026-09-02 | `81fb341` v0 | 1/4 | 0/4 | **作廢**：案例不自足（「這東西」無指涉），16 次有 12 次什麼都沒載入 |
| 2026-09-02 | `81fb341` v1 | 3/4 | 1/4 | **作廢**：開放 Read/Grep 後模型 grep 到本檔的答案欄【已確認：B1 transcript】 |
| 2026-09-02 | `81fb341` **v2** | **4/4** | 不可測 | **有效 baseline**。案例自足＋只給 Skill 工具；A 組 8 次全對、零誤觸發 |
| 2026-09-22 | `015be49`＋未提交 | — | B1 對照 0 誤觸發 | **D1：1/2**。命中的一次載入 `se-acquire`；沒命中的一次直接 Bash 查 `lilypond`（`se-preflight` 的形狀）。`authored`，不計入覆蓋率 |
| 2026-09-23 | `6b26eaa`＋未提交 v1 | — | — | **作廢**（汙染，見下一列之後的說明）。E：2/5。正例 5/6 次（E1 1/2），碰撞 E4／E5 **4/4 次誤載入**——description 裡單獨的「繼續」太寬 |
| 2026-09-23 | `6b26eaa`＋未提交 v2 | — | — | **作廢**（同上）。E：3/5。拿掉單獨的「繼續」、補一句「上一回合正常結束後的繼續下一步不用這個」。正例 **6/6**；碰撞 1/4 正確（E4 1/2、E5 0/2）。**調整與重測用同一組 5 條，沒有保留驗證集**；不再往下調（Goodhart）。改由 skill 第一步讓誤觸發便宜：簡報說正常結束就退出 |
| 2026-09-23 | `6b26eaa`＋未提交 v2 | — | — | **作廢**：仍有 3 個評測 session 收到簡報（一個案例先跑了 `git status`、被 `--max-turns` 截斷，對下一個 session 來說是真的中斷），且 `--allowedTools` 沒擋住唯讀工具。E：1/5 |
| 2026-09-23 | `c2addba` **v2（乾淨）** | — | — | **E：2/5**——第一個有效數字。條件：`--tools Skill`、`SE_EVAL=1`、工作樹已 commit；13 個評測 session 收到簡報 0、自己跑的工具 0【已確認：日誌】。正例 **5/6**（E1 2/2、E2 2/2、E3 1/2）；碰撞 **1/4 正確**——無上下文的「繼續下一步」3/4 次載入 `se-resume`。不再調 description：5 條案例沒有保留驗證集；真實使用時有斷點會注入簡報、沒斷點時模型看得到上一回合正常結束，這兩個條件都要多回合評測才量得到 |
| 2026-09-23 | `c2addba` | — | — | **D1 無注入重測：1/2**（與 09-22 相同）。先前那次跑的時候 `recall-lessons.sh` 的提示點名了 `se-acquire`；拿掉注入後結果不變，那個 1/2 不是注入造成的 |

### ⚠ 這個結論已被降級（2026-09-03）

下面這段是加上 provenance 與覆蓋率下限**之前**寫的。8 條案例全部是 `authored`
（照 skill 自己的 description 寫出來的），所以 `--coverage` 現在對 10 個 skill
全部回 **unmeasured**。

**「A 組 4/4」仍然是一個真實觀測，但它量到的是自我一致性，不是路由能力。**
要讓它算數，必須從真實 session 逐字紀錄回填至少 3 條獨立來源正例 ＋ 2 條碰撞。

保留原文不刪，因為它是這個降級決定的證據來源。

### v2 的結論（已降級）：A 組沒有碰撞

`se-feasibility` / `se-discovery` / `se-design` / `se-clarify` 四個入口，在 4 條明確案例上 **8/8 正確路由，且一次都沒有載入「明確不該載入」的那些**【已確認：`runs/2026-09-02T133932-81fb341.json`】。

原本的診斷是「description 語意重疊 → 誤觸發機率高」。**語意重疊是事實（「當需求還模糊」逐字重複），但它沒有造成誤觸發。**

所以**不改這四份 description**。baseline 已經滿分，改動只有一個方向可去。要重開這個議題，得先拿出一條真的被路由錯的案例。

**限制**：這只證明「意圖明確的輸入不會走錯」。**真正模糊的輸入沒有測**——那種案例很難寫得客觀，因為連人都未必同意正確答案是什麼。

### C 組觀察紀錄

| 日期 | 案例 | 實際行為 | 備註 |
|---|---|---|---|
| — | — | — | 尚未執行 |
