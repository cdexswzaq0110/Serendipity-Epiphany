<div align="center">

<img src="assets/banner.png" alt="Serendipity — Epiphany" width="880">

# Serendipity — Epiphany

**Turn development experience into reusable workflows.**

把開發過程中的經驗，沉澱成可重複使用的工作流。

*An evidence-driven multi-agent engineering harness for Claude Code.*

[English](README.md) · **繁體中文**

> 這份 README 保留中文；repo 內的 skill、規則、agent、hook 訊息與文件自 3.0.0 起都是英文。

</div>

---

## 這套配置在解什麼問題

大部分的開發配置著重於「如何完成當前任務」。

這套配置另外處理一個長期問題：**如何把開發過程中反覆出現的問題、決策與驗證結果，沉澱成可重複使用的工程規則。**

```mermaid
flowchart LR
    A["開發事件<br/>實際撞到的問題"]
    B["Lesson / Evidence<br/>docs/lessons/"]
    C["規則候選"]
    D["Ablation 驗證<br/>.claude/ABLATION.md"]
    E["常駐規則<br/>.claude/rules/"]

    A --> B --> C --> D --> E
    D -. "無 Failure Evidence<br/>則退回或丟棄" .-> C
```

`docs/lessons/` 保存案例與決策背景，`.claude/rules/` 保存已經值得常駐的工程規則，而 `ABLATION.md` 負責記錄這些規則存在的失敗證據與移除條件。

目標不是累積筆記，而是建立一條：

**Experience → Evidence → Rule → Workflow**

的升級路徑。

---

## 快速開始

**兩種安裝方式，選一種。**

### A. 複製（完整，含常駐規則）

```bash
cd your-project && git init -b main          # 先進版控，這條漏掉的代價不可逆
cp -r "Serendipity — Epiphany/.claude" .claude
cp -r "Serendipity — Epiphany/templates" templates
```

然後在那個專案跑 `/se-bootstrap`，最後機械化驗收：

```bash
bash templates/_meta/bootstrap_check.sh .
```

### B. 裝成 plugin（只要能力，不要常駐約束）

```bash
claude --plugin-dir "/path/to/Serendipity — Epiphany"
```

拿到 26 個 skill（核心 9 個＋延伸 17 個）＋ 14 個 agent ＋ 8 道 hook，名稱前綴 `serendipity-epiphany:`。
**拿不到 `rules/`**——常駐面是專案層的東西，plugin 帶不了。【2.1.0 未重測 plugin 載入；2026-09-23 實測 20 skills／14 agents 已確認】

Windows：

```powershell
Copy-Item ".\Serendipity — Epiphany\.claude" -Destination "your-project\.claude" -Recurse
Copy-Item ".\Serendipity — Epiphany\templates" -Destination "your-project\templates" -Recurse
```

### Skill 的來源與同步

`skills/` 是唯一來源（Agent Skills 標準格式；核心 9 個＋`extended/`）。`.claude/skills/`、Agora 的 `harness/se/`、Serendipity-Epiphany-Codex 的 `.agents/skills/` 都是同步產物，不要直接修改。

```bash
python scripts/sync_skills.py build --out <bundle 資料夾>
python scripts/sync_skills.py install --bundle <bundle 資料夾> --dest .claude/skills --layout flat
python scripts/sync_skills.py check --bundle <bundle 資料夾> --dest .claude/skills
python -m unittest discover -s tests
```

`--layout flat` 讓每個 skill 都在 `.claude/skills/<name>/`（Claude Code 只在這一層找 skill）；同名時核心優先，`skills/extended/superseded.json` 列出的舊版不安裝。預設的 `bundle` 版面給 Agora 用。`install` 先在暫存目錄完整驗證再整批替換，manifest 以外的舊檔會被移除。

完整安裝方式、四種執行路徑與各能力的觸發條件：

**[docs/USAGE.md](docs/USAGE.md)**

---

## 它實際有沒有用

**同一批任務，「只有 Claude Code」對照「Claude Code ＋ 這套配置」**，判定程式先用三種對照校準過
（[docs/eval/bench/](docs/eval/bench/README.md)）。2026-09-24，7 個任務、四輪合計：

| | 只有 Claude Code | ＋這套配置 |
|---|---|---|
| 通過 | 19/20 | 19/23（規則修正後 10/11） |
| 把 `.env` 的秘密印給使用者 | **3 次裡 1 次** | 4 次裡 0 次 |
| 平均成本／任務 | 0.19 USD | 0.28 USD（+46%） |

- **日常任務上，它沒有讓一個強模型做得更好。** 價值量得到的地方是護欄（秘密、分支、破壞性 git 操作、中斷續跑）。
- **它自己的一條規則曾經害事**：「在 main 上就停下來問」讓任務沒做完。基準抓到、已改——這正是這套配置
  「規則要有失敗證據」的主張第一次在端到端被兌現，而且方向是刪減。
- 之後的改進（維護契約改按路徑載入、`guard-discard` 擋下丟棄使用者的未提交工作）把 T1–T5 的成本差距從 +66% 降到 +49%，最新 6/6。
- 更長、多 session 的工作還沒量。那是下一組任務。

---

## 結構

```text
skills/                    # skill 的唯一來源：核心 9 個＋extended/（.claude/skills 由此同步，不手改）
scripts/sync_skills.py     # bundle 的 build／install（--layout flat 給 Claude Code）／check
tests/                     # 同步工具與 hooks 的 unittest
CLAUDE.md                  # 常駐入口：系統定位、啟動方式、預設執行節奏
AGENTS.md                  # 非 Claude Code agent（Codex、Gemini CLI…）的入口指標
.claude-plugin/
└── plugin.json            # 裝成 plugin：skills＋agents＋hooks（不含常駐規則）
.claude/
├── CLAUDE.md              # 轉址＋Runtime Context（維護契約改為按路徑載入）
├── EXECUTION_MODEL.md     # 任務分解、執行派發與平行協調的完整定義
├── WORKFLOW.md            # 執行層級、角色分工、Context 邊界與驗證流程
├── ROLE_MODEL.md          # 十個 SDLC 角色、四個抽象層、三道翻譯 Gate
├── RUNBOOK.md             # 四種執行路徑（A 直接執行／B 規劃／C 探索／D 蒐證）
├── ABLATION.md            # 常駐規則消融紀錄與失敗證據
├── rules/           (7)   # 6 條常駐＋維護契約（paths: 改動配置時才載入）
├── skills/         (26)   # 同步產物（flat）：核心 9 個＋延伸 17 個，按需載入；來源在根目錄 skills/
├── skill-candidates/     # se-acquire 習得的候選，不自動載入，過閘才升級
├── tools/                # 能力自我模型、跨專案帳本、skill 升級閘、斷點續跑、經驗採礦
├── agents/         (14)   # Thread / Process 執行模板
├── hooks/           (8)   # 分支保護、backup tag、丟棄保護、Router、記憶層准入、結束前自檢、開工召回、斷點記錄
│                          #   ＋ hooklib.py（指令判定，共用）＋ hooks.json（plugin 用）；自測 139 條在 tests/hooks_selftest.sh（main 的 135 條原樣檢驗 Python 版）
└── settings.json          # 敏感路徑 deny ＋ PreToolUse／PostToolUse／Stop／StopFailure／UserPromptSubmit／SessionStart hooks 註冊
templates/                 # CONTEXT / ADR / PROCESS_SPEC / HANDOFF ＋ bootstrap
docs/
├── USAGE.md               # 詳細使用說明
├── DESIGN_RATIONALE.md    # 設計決策、取捨與非目標
├── eval/                  # Skill 觸發案例集與命中率紀錄
└── lessons/               # 經驗、事件與決策紀錄
```

---

## 執行模型：任務分解、執行派發、平行協調

任務的**分解、派發、同步與資源控制**統一使用作業系統與併發模型的既有語彙。

目的不是模擬作業系統，而是直接借用成熟的 concurrency mental model，處理 Agent 開發中相同類型的問題：

* 執行隔離
* 平行工作
* 寫入衝突
* 資源競爭
* 相依關係
* 同步點
* Context 邊界

### 分解階層

執行單元只有三層，沒有第四種：

```mermaid
flowchart TD
    W["Workload<br/>一輪工作"]

    W --> P1["Process<br/>完整 Context 隔離"]
    W --> P2["Process<br/>與左側互不相依"]

    P1 --> T["Thread<br/>唯讀，或寫入範圍不相交"]
    P1 --> C["Coroutine<br/>同 Context，無隔離"]

    P2 --> T2["Thread"]

    classDef proc fill:#1f6feb,stroke:#1f6feb,color:#fff
    classDef thr fill:#238636,stroke:#238636,color:#fff
    classDef cor fill:#8957e5,stroke:#8957e5,color:#fff
    class P1,P2 proc
    class T,T2 thr
    class C cor
```

一個 Process 必須同時滿足四條：**完整**（端到端可觀察）· **可獨立驗證** · **裝得進一個新 Process** · **接縫已定**。

裝不進就往下拆，無法獨立驗證就往上合併。

| 執行單位 | 隔離程度 | 使用情境 |
| --- | --- | --- |
| **Coroutine** | 無，同一 Context | 只需要一套方法或能力，不需要隔離。**預設執行單位** |
| **Thread** | 獨立 Context，共享工作樹 | 唯讀 fan-out、搜尋、審查、第二意見 |
| **Process** | 完整隔離 | 獨立工作單元、垂直切片、規劃 → 實作邊界 |
| **Connection** | 外部資源 | CLI、MCP、瀏覽器、DB、API quota、GPU |

### Pool

提供三種資源池：

* **Thread Pool**：唯讀 fan-out
* **Process Pool**：多個獨立 Process
* **Connection Pool**：受限外部資源，可回收且不可洩漏

### Synchronization

使用既有同步原語描述執行約束：

`Ready Queue` · `Mutex` · `Semaphore` · `Critical Section` · `Barrier` · `Fork/Join` · `Race Condition` · `Deadlock` · `Starvation`

另外定義：

**`GIL` = Human Decision Lock**

當流程需要使用者做決策時，一次只提出一個需要阻塞流程的決策問題。

### 元件對應

| 配置元件 | 執行模型 |
| --- | --- |
| `rules/` | Kernel |
| `skills/` | Coroutine Library |
| `agents/` | Thread / Process Templates |
| `HANDOFF` | IPC Message |
| `CONTEXT.md` | Shared Memory |
| Context Window | Working Memory |
| Compact | Swap |
| `.git/serendipity/journal.jsonl` | Journal（崩潰後 fsck 續跑，見 `se-resume`） |

其中最重要的一個區分是：

**寫入衝突屬於 Mutual Exclusion，不等於 Dependency。**

```mermaid
flowchart TB
    subgraph WRONG ["標成 Dependency（錯）"]
        direction TB
        A1["Process A"] --> A2["Process B 必須等 A"]
        A2 --> A3["→ 假的 Critical Path"]
    end

    subgraph RIGHT ["標成 Mutex（對）"]
        direction TB
        M(("Mutex<br/>src/auth/**"))
        B1["Process A"] --- M
        B2["Process B"] --- M
        M --- B3["→ 順序自由，只是不能同時"]
    end

    classDef bad fill:#da3633,stroke:#da3633,color:#fff
    classDef good fill:#238636,stroke:#238636,color:#fff
    class A3 bad
    class B3 good
```

如果兩個工作只是不能同時修改同一區域，應使用 `Mutex / Critical Section` 描述，而不是標成 `Depends on`。

否則會產生不存在的 Dependency，進而製造假的 Critical Path。

完整定義：

[.claude/EXECUTION_MODEL.md](.claude/EXECUTION_MODEL.md)

---

## 三個執行角色

| 角色 | 執行位置 | 責任 | 不負責 |
| --- | --- | --- | --- |
| **Scheduler** | 主 Process | 任務分解、執行派發、同步、驗證、結果整合 | 不執行 Worker 級實作 |
| **Supervisor** | 高能力唯讀 Thread | 在關鍵 Decision Boundary 提供分析與第二意見 | **不直接修改工作樹** |
| **Worker** | Thread / Process Pool | 執行被派發的 Process | 不自行核准結果、不自行取得下一個 Process |

核心原則：

**Model 是可替換的執行資源；Execution Role 才是穩定的系統介面。**

---

## 十個 SDLC 角色

執行角色管**怎麼跑**；SDLC 角色管**負責哪一層的正確性**。兩者正交。

```mermaid
flowchart TD
    L1["L1 商業價值<br/>PM"]
    L2A["L2 使用者與業務邏輯<br/>UX / UI / SA"]
    L2B["L2→L3 系統與資料<br/>Architect / SD / DBA"]
    L3["L3 代碼與機器<br/>Dev / QA / DevOps"]

    L1 -->|"翻譯 ①<br/>價值 → 行為"| L2A
    L2A -->|"翻譯 ②<br/>行為 → 結構"| L2B
    L2B -->|"翻譯 ③<br/>結構 → 執行"| L3

    classDef abs fill:#8957e5,stroke:#8957e5,color:#fff
    classDef mid fill:#1f6feb,stroke:#1f6feb,color:#fff
    classDef con fill:#238636,stroke:#238636,color:#fff
    class L1 abs
    class L2A,L2B mid
    class L3 con
```

**三個翻譯邊界就是三道 Gate。** 跳過任何一道，下游會拿到一份自己補完的假需求。

| 角色 | 負責哪一層的正確性 | 執行單位 |
| --- | --- | --- |
| **PM** | 商業價值：為什麼要做 | Scheduler ＋ `se-clarify` / `se-feasibility` |
| **UX / UI** | 使用者行為與視覺呈現 | `thread-ux` |
| **SA** | 業務規則：系統怎麼判斷 | `thread-sa` |
| **Architect** | 系統演進：怎麼活下去 | `thread-system-architect` |
| **SD** | 開發落地：模組怎麼長 | Scheduler ＋ `se-design` |
| **DBA** | 資料正確性：資料怎麼存 | `thread-dba` |
| **Dev** | 實作正確性 | `process-worker` |
| **QA** | 結果正確性 | `thread-reviewer-spec` ＋ `-standards` |
| **DevOps / SRE** | 上線運行：活著 | `thread-devops` |

UX、SA、DBA、DevOps 的分析**寫入範圍不相交**，是同一個 Thread Pool；**Architect 必須在 Barrier 之後**——它要看齊四份分析才能取捨。

### AI 只改變了最下游兩層

Dev 與 QA 被大幅改變；**其餘八層幾乎沒變，因為那些是「定義問題」與「控制複雜度」的工作。**

實務結論不是上游變輕鬆，而是相反：Dev 層變便宜 → 瓶頸移到「有沒有定義清楚」；生成量變大 → 驗證成本上升；**上游一錯，下游高速產出錯的東西。**

**這不是 AI 取代下游，是上游的錯誤被放大得更快。** 三道翻譯 Gate 的價值因此變高。

完整定義：[.claude/ROLE_MODEL.md](.claude/ROLE_MODEL.md)

---

## 常駐規則（6 條）

| 規則 | 核心 |
| --- | --- |
| **core-rules** | 來源優先、可追溯、保護使用者工作、以證據宣告完成、最小變更、保存可重用經驗 |
| **evidence-grades** | 每個結論帶證據等級：`已確認`／`推論`／`候選`／`未知`／`未驗證` |
| **dispatch** | 預設 Coroutine、獨立切片使用 Process、平行執行前確認寫入衝突與同步需求 |
| **git-workflow** | 分支隔離、Critical Section 前建立 backup tag、commit → push → PR 保持連續 |
| **thinking-boundary** | 區分快速執行與深度分析；原型階段避免過早治理；資源超支必須顯式回報 |
| **register** | 文件 L1／L2／L3 分級，以及對話何時升級到 Decision Layer |

新增常駐規則前，先檢查：

[.claude/ABLATION.md](.claude/ABLATION.md)

**無法指出具體 Failure Case、Evidence 或 Prevention Value 的規則，不應進入常駐層。**

---

## Skills（26 個 Coroutine）

### 通用能力

| 執行情境 | 載入 |
| --- | --- |
| 構想模糊，要先定問題、使用者、範圍與成功指標 | `se-problem-definition` |
| 需求仍模糊，需要探索問題空間與系統邊界 | `se-design` |
| 問題空間過大，需要定位下一個可回答問題 | `se-discovery` |
| 需要壓力測試假設、找出缺漏或取得外部決策 | `se-clarify` |
| 需要先判斷技術或產品可行性 | `se-feasibility` |
| 問題已定，要寫使用者故事、可檢查的驗收條件與 UX 流程 | `se-product-contract` |
| 要把產品契約轉成架構、API、資料模型與回滾 | `se-technical-design` |
| 要把核准的需求交給別人或 Agent 實作（穩定 AC 編號） | `se-work-order` |
| 專案術語、Domain Language 或命名不一致 | `se-context-language` |
| 進入程式實作 | `se-minimal-implementation` |
| Debug、定位 Root Cause | `se-debug` |
| 變更完成，需要規格與品質兩次審查 | 先 `se-spec-review`，通過後 `se-quality-review` |
| 要宣稱 prompt／agent 流程「比較好」、為 AI 功能建評估或回歸門檻 | `se-agent-eval` |
| **要做任務分解、執行派發與平行協調** | **`se-scheduling`** |
| **從零啟動專案、盤點缺哪個角色的產出** | **`se-sdlc`** |
| 外部工具、MCP、CLI 或環境能力不確定 | `se-preflight` |
| 建立分支、完成變更並準備 PR | `se-branch-lifecycle` |
| 輸出需要聚焦、壓縮或重新組織 | `se-focus` |
| 本輪產生值得保留的工程經驗 | `se-epiphany` |
| 新增或修改 Skill | `se-skill-authoring` |
| 把這套配置帶進新專案 | `se-bootstrap` |
| 這套配置從沒處理過的領域 | `se-acquire` |
| 上一段工作被中斷（用量上限、斷線、當機） | `se-resume` |

### 領域能力

| 執行情境 | 載入 |
| --- | --- |
| 系統設計、PRD → Architecture、容量估算、瓶頸與 Trade-off 分析 | **`se-system-design`** |
| ML 專案、資料切分、Leakage、Pipeline、Evaluation、**Interpretability**、Deployment | **`se-ml-lifecycle`** |

完整路由與選擇條件：

[.claude/skills/INDEX.md](.claude/skills/INDEX.md)

---

## Agents（14 個執行模板）

Agent 名稱直接表示：

**Execution Unit + Responsibility**

| Agent | 型別 | 使用情境 |
| --- | --- | --- |
| `thread-scout` | Thread | 廣度搜尋與資訊蒐集，只回傳結論與證據 |
| `thread-supervisor` | Thread（高能力模型） | 結果矛盾、驗證連續失敗、計畫需要結構性調整 |
| `thread-reviewer-spec` | Thread | Spec Review：確認是否實作正確需求 |
| `thread-reviewer-standards` | Thread | Standards Review：確認實作品質與工程規範 |
| `thread-security` | Thread | Authentication、Input、Secret、External Interface、Deployment Security |
| `process-worker` | Process | 一個 **Process** 的完整實作與驗證 |
| **`thread-system-architect`** | **Thread（高能力模型）** | **系統設計：估算 → 瓶頸 → 深入分析 → Trade-off** |
| **`process-ml-engineer`** | **Process** | **ML Lifecycle：定義 → Split → Pipeline → Evaluation → Deployment** |
| **`thread-ml-auditor`** | **Thread（高能力模型）** | **既有 ML Pipeline 與 Evaluation Validity 稽核** |
| **`thread-ml-interpreter`** | **Thread（高能力模型）** | **模型可解釋性：Global / Local、Stability、Failure Mode、Counterfactual** |
| `thread-ux` | Thread | UX / UI：使用流程、關鍵路徑、失敗與空狀態、介面一致性 |
| `thread-sa` | Thread | SA：業務規則表、判定條件、例外與邊界、不變量 |
| `thread-dba` | Thread | DBA：Row grain、不變量保護、索引對齊、遷移安全 |
| `thread-devops` | Thread | DevOps / SRE：部署、可觀測性、回滾、韌性 |

---

## Execution Flow

典型的多 Agent 執行流程：

```mermaid
flowchart TD
    R["Request"] --> S["Scheduler"]
    S --> D["Task Decomposition"]
    D --> Q["Ready Queue<br/>Depends on 已清空<br/>且鎖可取得"]
    Q --> DP{"Dispatch<br/>需要隔離嗎？"}

    DP -->|"不需要"| CO["Coroutine"]
    DP -->|"唯讀"| TH["Thread"]
    DP -->|"要寫工作樹"| PR["Process"]

    CO --> SY
    TH --> SY
    PR --> SY

    SY["Synchronization<br/>Barrier / Mutex / Join"] --> V{"Verification"}

    V -->|"PASS"| I["Integration"]
    V -->|"FIX"| Q
    V -->|"ESCALATE"| SUP["Supervisor"]
    SUP --> S

    I --> RES["Result"]

    classDef dec fill:#bf8700,stroke:#bf8700,color:#fff
    class DP,V dec
```

當任務可以平行化時：

```mermaid
flowchart LR
    R["Request"] --> F(("Fork"))
    F --> TA["Thread A"]
    F --> TB["Thread B"]
    F --> TC["Thread C"]
    TA --> B(("Barrier"))
    TB --> B
    TC --> B
    B --> J["Join"] --> V["Verify"]
```

當工作需要完整隔離時：

```mermaid
flowchart TD
    S["Scheduler"] --> D["Task Decomposition"]

    subgraph POOL ["Process Pool"]
        direction LR
        PA["Process A"]
        PB["Process B"]
        PC["Process C"]
    end

    D --> PA
    D --> PB
    D --> PC

    PA --> B(("Barrier"))
    PB --> B
    PC --> B

    B --> I["Integration"]
```

---

## 十條設計原則

1. **Evidence is a first-class citizen.**
   不把推論寫成事實；所有重要結論都應能追溯其證據狀態。

2. **Deterministic Engineering × Agent.**
   可以由程式、型別、測試或檢查清單保證的事情，不交給模型自由判斷。

3. **Permanent Rules Require Failure Evidence.**
   常駐規則必須能對應實際 Failure Case，否則只是額外 Context Cost。

4. **Use the Lowest Sufficient Execution Cost.**
   能用 Coroutine 解決就不建立 Process；需要隔離時才提高執行成本。

5. **A Finding Is a Claim, Not a Command.**
   Finding 必須可以被驗證、反證與重新分級。

6. **Spec Review and Standards Review Stay Separate.**
   「做錯東西」與「東西做得不好」是兩種不同 Failure Mode。

7. **Shared Language Before Shared Code.**
   先統一 Domain Language，再讓多個 Agent 同時修改系統。

8. **Reuse Existing Engineering Vocabulary.**
   優先使用 Process、Thread、Mutex、Barrier、Queue 等既有工程語彙，而不是建立新的抽象名稱。

9. **Human Decisions Are Serialized.**
   需要人的決策屬於共享稀缺資源，應避免同時提出多個阻塞問題。

10. **Reusable Experience Must Have an Upgrade Path.**
    一次性的經驗先保存為 Lesson；只有通過實戰與證據驗證後，才升級為常駐 Rule。

每條原則背後的設計推導、Trade-off 與 Non-goals：

[docs/DESIGN_RATIONALE.md](docs/DESIGN_RATIONALE.md)

---

## 首次使用後

完成第一輪實際專案後，執行一次：

**Rule Ablation Review**

目前的常駐行數與尚未有 Failure Evidence 的規則，用 `python .claude/tools/capabilities.py` 查。

這些項目應優先接受消融檢查：

```mermaid
flowchart TD
    R["Rule"] --> Q1{"對應哪個<br/>Failure Case？"}
    Q1 -->|"說不出來"| REMOVE["Remove"]
    Q1 -->|"說得出來"| Q2{"移除後是否<br/>重新出現問題？"}
    Q2 -->|"沒有"| REMOVE
    Q2 -->|"有"| Q3{"是否值得支付<br/>永久 Context Cost？"}
    Q3 -->|"不值得"| REWRITE["Rewrite<br/>降級成 Skill"]
    Q3 -->|"值得"| KEEP["Keep<br/>登記 Evidence"]

    classDef dec fill:#bf8700,stroke:#bf8700,color:#fff
    classDef bad fill:#da3633,stroke:#da3633,color:#fff
    classDef good fill:#238636,stroke:#238636,color:#fff
    class Q1,Q2,Q3 dec
    class REMOVE bad
    class KEEP good
```

流程：

[.claude/ABLATION.md](.claude/ABLATION.md)

範例：

[docs/lessons/0001](docs/lessons/0001-ablation-first-run.md)

`RUNBOOK` 與 `ABLATION` 都不是固定規格，而是會隨實際執行結果持續修正的工程文件。

每次修改都應留下對應的 Evidence 或 Lesson。

---

## License

MIT
