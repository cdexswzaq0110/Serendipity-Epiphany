# 2.2.0 覆蓋度對照：外部 harness、課程與 Agora 的實跑

> 方法照 L0006：先對照，再決定加什麼。常駐面每一條都要有失敗證據（維護契約 #6），所以這次**常駐面零新增**，缺口一律補在按需載入的 skill 或 lesson。

## 來源

| 代號 | 來源 | 性質 |
|---|---|---|
| G | [claude-Godzilla-z](https://github.com/Zenobia000/claude-Godzilla-z)：PLAYBOOK、golden rules、code review、WORKFLOW | 外部 harness |
| C | AI Agent 20 小時課程（`awesome-ai-agent-tutorials-2026`）：M5 workflow vs agent、AGENTS.md、M8 面試 | 外部課程 |
| S | Stanford CS329Z Engineering AI Agents（Fall 2026，cs329z.stanford.edu）：L5 harness、L8 多代理、L9 最佳化、L13／L15 評估、L17 安全 | 外部課程 |
| A | [Agora](https://github.com/cdexswzaq0110/Agora) v0.8.2–v0.9：用這份 bundle 的 coding agent 編排工具，2026-11-30 用真模型實跑 | 自己的失敗證據 |

## 對照

| 來源 | 條目 | 2.1.0 的狀態 | 這次怎麼處理 |
|---|---|---|---|
| G | 開工前一句話分流（A 直接做／B 規劃／C 撥霧） | 已覆蓋：`RUNBOOK.md` 的 A／B／C／D（多一個 D 先蒐證） | 不動 |
| G | 垂直切片：完整、可單獨驗證、塞得進一個新 context | 已覆蓋：`se-design` 縱切成片；`se-technical-design` 一行帶過 | **補強** `se-technical-design`（A 的證據） |
| G | golden rules：以證據宣告完成、最小變更、保護使用者工作 | 已覆蓋：`rules/evidence-grades.md`、`se-minimal-implementation`、丟棄保護 hook | 不動 |
| G | 穩定 ID 串起需求、驗收、實作、證據 | 已覆蓋：`se-work-order` 穩定 AC 編號 | 不動 |
| G | Spec 與 Standards 兩軸分開審 | 已覆蓋：`se-spec-review`→`se-quality-review`，品質審查不看規格結論 | 不動 |
| G | 規則要有失敗證據才留下 | 已覆蓋：`ABLATION.md`（這套配置的原創做法） | 不動 |
| G | 文件只寫「會替誰省掉一次來回」的 | 已覆蓋：`templates/` 依需要取用、不強制填滿 | 不動 |
| C | 步驟固定的寫成 workflow，看結果才知道下一步才用 agent | 已覆蓋：`se-minimal-implementation`「先問需不需要模型」、`EXECUTION_MODEL.md` | 不動 |
| C | 寫入一律 approve → execute → verify；迴圈有上限 | 已覆蓋：hooks 的確定性閘、`se-debug` 三次規則 | 不動 |
| S | 評估的四元組、隱藏評分器、pass@k／pass^k、LLM 評審 | **缺口**：全庫 0 處提到 | **新增** `se-agent-eval`（S＋A 的證據）、L0019 |
| S | prompt injection、紅隊、輸出護欄 | **缺口**：全庫 0 處 | **不納入**：這套配置沒有撞過對應的失敗；先留在候選，撞到再補 |
| S | 最佳化（GEPA、MIPROv2、GRPO） | 缺口 | **不納入**為獨立能力：`se-agent-eval` 步驟 8 只要求「錯誤分析在改 prompt 之前、調參與報告題目分開」；權重最佳化不在 coding harness 的範圍 |
| S | 多代理：worktree 隔離、任務帳本 | 已覆蓋：`rules/dispatch.md` Process、`se-scheduling` | 不動 |
| S | context 工程與記憶 | 已覆蓋：context 瘦身（PR #15）、記憶層准入、lessons 帳本 | 不動 |
| A | 依分層切任務、最後才補測試 → 前幾片無法單獨驗證，34.4 分鐘 | 部分覆蓋（見 G 垂直切片） | **補強** `se-technical-design`：驗證與反模式各一條 |
| A | 從 agent session 裡啟動的 CLI 繼承宿主環境，認證失敗，整輪白跑 | 部分覆蓋：`se-preflight` 只講 Windows／WSL | **補強** `se-preflight`、L0018 |
| A | 把測試題寫成使用者的作品；從二手文件搬數字 | 相鄰：L0008／L0010 講自我描述要對照 | **新增** L0017（對外材料的出處） |
| A | 只有一個成功例子就宣稱可靠 | 缺口（同 S 評估） | 併入 `se-agent-eval`、L0019 |
| A | 需求分析先查環境、只用已安裝的套件 | 已覆蓋：`se-minimal-implementation` 階梯的「已裝依賴」、`se-work-order` 先唯讀查慣例 | 不動 |
| A | 最多 3 片、文件「驗證指令」當後備、`docs/agora/` 不是專案內容 | Agora 專屬 | **不納入**：是那個工具的參數，不是通則 |

## 結果

- 20 條裡 11 條已覆蓋，不動。
- 3 條補強既有 skill 的內文（`se-technical-design`、`se-preflight`；不改 description，維護契約 #8 不受影響）。
- 3 條新增：1 個延伸 skill（`se-agent-eval`）與 3 則 lesson（L0017–L0019）。
- 3 條不納入（prompt injection 沒有失敗證據、權重最佳化不在範圍、Agora 專屬參數），理由寫在上表。

## 未驗證

- `se-agent-eval` 的觸發率：`docs/eval/trigger-cases.md` F 組已寫好，還沒跑。
- 外部條目的對照是讀文件做的，G 的內容以 2026-11-30 讀到的版本為準。
