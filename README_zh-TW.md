<p align="center">
  <img src="https://brands.home-assistant.io/_/homeassistant/icon.png" alt="Home Assistant" width="100"/>
</p>

<h1 align="center">Woow HA Blueprint 藍圖合集</h1>

<p align="center">
  <strong>20 個經過生產驗證的 Home Assistant 自動化與腳本藍圖</strong><br/>
  智慧家庭自動化一鍵部署 — 從燈光控制到空調同步、語音指令到場景循環。
</p>

<p align="center">
  <a href="#功能特色">功能</a> &bull;
  <a href="#架構設計">架構</a> &bull;
  <a href="#藍圖目錄">目錄</a> &bull;
  <a href="#安裝方式">安裝</a> &bull;
  <a href="#截圖展示">截圖</a> &bull;
  <a href="#測試驗證">測試</a> &bull;
  <a href="#更新紀錄">更新</a> &bull;
  <a href="README.md">English</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Home%20Assistant-2025.4+-41BDF5?logo=homeassistant&logoColor=white" alt="HA 2025.4+"/>
  <img src="https://img.shields.io/badge/藍圖總數-20-blue" alt="20 Blueprints"/>
  <img src="https://img.shields.io/badge/自動化-18-green" alt="18 Automation"/>
  <img src="https://img.shields.io/badge/腳本-2-orange" alt="2 Script"/>
  <img src="https://img.shields.io/badge/測試通過率-100%25-brightgreen" alt="100% Pass"/>
  <img src="https://img.shields.io/badge/授權-MIT-yellow" alt="License"/>
</p>

---

## 總覽

**Woow HA Blueprint 藍圖合集**是一套完整的、經過生產驗證的 20 個 Home Assistant 藍圖（18 個自動化 + 2 個腳本），專為實際智慧家庭部署設計。每個藍圖遵循一致的架構模式：**可配置觸發 → 條件過濾 → 智慧動作 → 可選通知**。

<p align="center">
  <img src="docs/screenshots/03_blueprint_list.png" alt="HA 藍圖列表" width="800"/>
</p>

### 為什麼選擇這套合集？

| 問題 | 解決方案 |
|------|----------|
| HA 自動化 YAML 語法複雜且容易出錯 | 即用型藍圖，透過 UI 引導式配置 |
| 不同設備需要不同的觸發邏輯 | 涵蓋 6 種觸發類型：state、time、time_pattern、numeric_state、calendar、conversation |
| 條件設定常常被遺漏 | 每個藍圖內建時段、星期、全域條件過濾 |
| 看不到自動化執行狀態 | 可選的雙通知系統（持久通知 + 推播通知） |
| 場景/腳本缺乏排程能力 | 多種時間排程器（單次、多時段、秒/分/時模式） |
| 空調設備無法同步 | 雙向多空調同步，完整支援 HVAC 屬性 |
| 照明需求隨時段變化 | 6 時段自適應照明，每時段獨立亮度/色溫設定 |

---

## 功能特色

### 觸發類型分類

| 類別 | 數量 | 說明 |
|------|------|------|
| **狀態變化** | 8 | 回應實體狀態轉換（開關、感測器、二元感測器、待辦） |
| **時間排程** | 5 | 定時執行（固定時間、time_pattern 秒/分/時） |
| **數值閾值** | 1 | 遲滯雙閾值控制（溫室環控） |
| **行事曆事件** | 1 | 行事曆開始/結束事件觸發（含偏移） |
| **語音指令** | 1 | HA Conversation 語音觸發自動化 |
| **腳本呼叫** | 2 | 可重複使用的燈光/場景循環腳本藍圖 |

### 統一架構設計

所有藍圖共享一致的設計模式：

- **輸入群組** — Material Design Icons 分類，UI 直覺易用
- **時間/星期條件** — 限制執行時段與生效星期
- **全域條件** — 使用者自定義條件選擇器，彈性無限
- **Jinja 模板支援** — 通知內容完全自訂
- **防呆機制** — 空實體清單保護，自動建立錯誤通知
- **雙重通知** — persistent_notification + notify.notify 最大化可見度

---

## 架構設計

### 藍圖執行流程

```
┌─────────────────────────────────────────────────────────┐
│                    觸發層 TRIGGER                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │  狀態    │ │  時間    │ │  數值    │ │  行事曆  │   │
│  │  變化    │ │  模式    │ │  狀態    │ │  事件    │   │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘   │
│       └──────┬─────┴──────┬─────┴──────┬─────┘          │
└──────────────┼────────────────────────────────────────────┘
               ▼
┌─────────────────────────────────────────────────────────┐
│                   條件層 CONDITION                        │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐ │
│  │  時間窗口    │ │  星期過濾    │ │  全域條件        │ │
│  │ (after/before)│ │  (weekday)   │ │ (user-defined)   │ │
│  └──────┬───────┘ └──────┬───────┘ └────────┬─────────┘ │
│         └────────┬───────┴──────────────────┘            │
└──────────────────┼───────────────────────────────────────┘
                   ▼
┌─────────────────────────────────────────────────────────┐
│                    動作層 ACTION                          │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐ │
│  │  實體控制    │ │  場景/腳本   │ │  通知推播        │ │
│  │              │ │  批次執行    │ │  (可選雙重)      │ │
│  └──────────────┘ └──────────────┘ └──────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### 藍圖關聯圖

```mermaid
graph TD
    subgraph "觸發類型"
        T1[狀態變化]
        T2[時間 / 時間模式]
        T3[數值狀態]
        T4[行事曆事件]
        T5[語音指令]
    end

    subgraph "自動化藍圖"
        A1[adalight<br/>自適應燈光]
        A2[adascene_multi<br/>多時段場景]
        A3[adascene_single<br/>單時段場景]
        A4[binary_sensor_trigger_light<br/>感應開燈]
        A5[binary_sensor_trigger_things<br/>感應觸發場景]
        A6[calendar_trigger_things<br/>行事曆觸發]
        A7[entity_state_trigger_notify<br/>狀態變化通知]
        A8[greenhouse<br/>環境數值控制]
        A9[light_sync_cover_and_fan<br/>燈光同步比例裝置]
        A10[scenes_loop_detail<br/>場景循環詳細版]
        A11[scenes_loop_simple<br/>場景循環簡易版]
        A12[switch_trigger_lights<br/>開關控制實體]
        A13[switch_trigger_things<br/>開關觸發場景]
        A14[sync_climate<br/>空調同步]
        A15[time_pattern_complex<br/>秒分時三合一]
        A16[time_pattern_simple<br/>秒數觸發]
        A17[todo_trigger_notify<br/>待辦事項通知]
        A18[voice_trigger_things<br/>語音觸發]
    end

    subgraph "腳本藍圖"
        S1[light_loop<br/>12模式燈光循環]
        S2[scene_loop<br/>場景循環控制]
    end

    T1 --> A1 & A4 & A5 & A7 & A9 & A10 & A11 & A12 & A13 & A14 & A17
    T2 --> A2 & A3 & A15 & A16 & A17
    T3 --> A8
    T4 --> A6
    T5 --> A18

    A10 -.->|使用| S1
    A10 -.->|使用| S2
    A11 -.->|使用| S2
```

---

## 藍圖目錄

> 點擊任一藍圖名稱可檢視**完整文件**（安裝、配置、範例、疑難排解）。

### 自動化藍圖（18 個）

#### 燈光與環境

| 藍圖 | 觸發方式 | 說明 | 文件 |
|------|----------|------|------|
| **adalight** | state + time | 晝夜節律自適應照明 — 6 個時段自動調整亮度與色溫 | [詳情](blueprints/adalight/) |
| **light_sync_cover_and_fan** | state | 燈光比例同步 — 將燈光亮度對應到窗簾位置與風扇轉速 | [詳情](blueprints/light_sync_cover_and_fan/) |
| **greenhouse** | numeric_state | 遲滯環境控制器 — 雙高低閾值，適用溫度、濕度、CO₂ 等 | [詳情](blueprints/greenhouse/) |
| **sync_climate** | state | 雙向多空調同步 — HVAC 模式、溫度、風速、擺風、預設、濕度 | [詳情](blueprints/sync_climate/) |

#### 場景與腳本執行

| 藍圖 | 觸發方式 | 說明 | 文件 |
|------|----------|------|------|
| **adascene_single** | time | 單一定時觸發 — 每天指定時間執行選定的場景/腳本 | [詳情](blueprints/adascene_single/) |
| **adascene_multi** | time (×10) | 10 時段排程器 — 每天 10 個不同時間點執行不同場景/腳本 | [詳情](blueprints/adascene_multi/) |
| **scenes_loop**（詳細版 + 簡易版） | state | 場景循環 — 透過 input_boolean 控制多場景循環播放 | [詳情](blueprints/scenes_loop/) |

#### 感測器與開關觸發

| 藍圖 | 觸發方式 | 說明 | 文件 |
|------|----------|------|------|
| **binary_sensor_trigger_light** | state | 感應開關燈 — PIR 偵測到移動開燈，超時自動關閉 | [詳情](blueprints/binary_sensor_trigger_light/) |
| **binary_sensor_trigger_things** | state | 雙模式感應觸發 — 偵測到/未偵測到分別執行不同場景/腳本 | [詳情](blueprints/binary_sensor_trigger_things/) |
| **switch_trigger_lights** | state | 多開關控制多實體 — 多個開關對應切換多個燈光/裝置 | [詳情](blueprints/switch_trigger_lights/) |
| **switch_trigger_things** | state | 多開關觸發場景 — 任一監控開關啟動時執行選定場景/腳本 | [詳情](blueprints/switch_trigger_things/) |

#### 時間模式排程

| 藍圖 | 觸發方式 | 說明 | 文件 |
|------|----------|------|------|
| **time_pattern_trigger_things**（簡易版 + 三合一版） | time_pattern | 秒/分/時間隔排程 — 週期性場景/腳本執行 | [詳情](blueprints/time_pattern_trigger_things/) |

#### 行事曆與待辦

| 藍圖 | 觸發方式 | 說明 | 文件 |
|------|----------|------|------|
| **calendar_trigger_things** | calendar (×2) | 行事曆事件執行 — 事件開始/結束觸發，支援偏移與通知 | [詳情](blueprints/calendar_trigger_things/) |
| **todo_trigger_notify** | state + time_pattern | 待辦雙觸發通知 — 即時通知 + 每 N 小時週期提醒 | [詳情](blueprints/todo_trigger_notify/) |

#### 通知與語音

| 藍圖 | 觸發方式 | 說明 | 文件 |
|------|----------|------|------|
| **entity_state_trigger_notify** | state | 通用狀態變化通知 — 雙重持久通知 + 推播通知 | [詳情](blueprints/entity_state_trigger_notify/) |
| **voice_trigger_things** | conversation | 語音觸發執行 — HA Conversation 語音指令觸發場景/腳本 | [詳情](blueprints/voice_trigger_things/) |

### 腳本藍圖（2 個）

| 藍圖 | 說明 | 文件 |
|------|------|------|
| **light_loop** | 12 模式燈光循環控制 — 同步/非同步執行，RGB 與色溫支援 | [詳情](blueprints/light_loop/) |
| **scene_loop** | 場景循序/同時執行器 — 可設定間隔、循環次數、執行模式 | [詳情](blueprints/scene_loop/) |

### 已整合的獨立倉庫

本合集整合了以下獨立 GitHub 倉庫（所有文件保留於 `blueprints/` 子目錄）：

| 獨立倉庫 | 藍圖 |
|----------|------|
| [HA_blueprint_scene_loop](https://github.com/WOOWTECH/HA_blueprint_scene_loop) | [scene_loop](blueprints/scene_loop/) |
| [HA_blueprint_light_loop](https://github.com/WOOWTECH/HA_blueprint_light_loop) | [light_loop](blueprints/light_loop/) |
| [HA_blueprint_time_pattern_trigger_things](https://github.com/WOOWTECH/HA_blueprint_time_pattern_trigger_things) | [time_pattern_trigger_things](blueprints/time_pattern_trigger_things/) |
| [HA_blueprint_todo_trigger_notify](https://github.com/WOOWTECH/HA_blueprint_todo_trigger_notify) | [todo_trigger_notify](blueprints/todo_trigger_notify/) |
| [HA_blueprint_switch_trigger_lights](https://github.com/WOOWTECH/HA_blueprint_switch_trigger_lights) | [switch_trigger_lights](blueprints/switch_trigger_lights/) |
| [HA_blueprint_switch_trigger_things](https://github.com/WOOWTECH/HA_blueprint_switch_trigger_things) | [switch_trigger_things](blueprints/switch_trigger_things/) |
| [HA_blueprint_calendar_trigger_things](https://github.com/WOOWTECH/HA_blueprint_calendar_trigger_things) | [calendar_trigger_things](blueprints/calendar_trigger_things/) |
| [HA_blueprint_entity_state_trigger_notify](https://github.com/WOOWTECH/HA_blueprint_entity_state_trigger_notify) | [entity_state_trigger_notify](blueprints/entity_state_trigger_notify/) |
| [HA_blueprint_voice_trigger_things](https://github.com/WOOWTECH/HA_blueprint_voice_trigger_things) | [voice_trigger_things](blueprints/voice_trigger_things/) |
| [HA_blueprint_greenhouse](https://github.com/WOOWTECH/HA_blueprint_greenhouse) | [greenhouse](blueprints/greenhouse/) |
| [HA_blueprint_scenes_loop](https://github.com/WOOWTECH/HA_blueprint_scenes_loop) | [scenes_loop](blueprints/scenes_loop/) |
| [HA_blueprint_light_sync_cover_and_fan](https://github.com/WOOWTECH/HA_blueprint_light_sync_cover_and_fan) | [light_sync_cover_and_fan](blueprints/light_sync_cover_and_fan/) |
| [HA_blueprint_sync_climate](https://github.com/WOOWTECH/HA_blueprint_sync_climate) | [sync_climate](blueprints/sync_climate/) |
| [HA_blueprint_binary_sensor_trigger_things](https://github.com/WOOWTECH/HA_blueprint_binary_sensor_trigger_things) | [binary_sensor_trigger_things](blueprints/binary_sensor_trigger_things/) |

---

## 安裝方式

### 方法一：HACS 整合套件安裝（推薦）

透過 HACS 安裝 **Blueprint Manager** 自定義整合，自動部署所有藍圖並提供管理面板。

1. 將此倉庫加入 HACS 自定義倉庫：
   - HACS → **整合** → **⋮** → **自定義倉庫**
   - URL：`https://github.com/WOOWTECH/Woow_ha_blueprint`
   - 類別：**Integration**
2. 從 HACS 安裝 **Blueprint Manager**
3. 重啟 Home Assistant
4. 前往 **設定** → **裝置與服務** → **新增整合** → 搜尋 **Blueprint Manager**
5. 完成！所有 18 個藍圖自動部署，側邊欄出現管理面板。

**功能：**
- 自動部署所有藍圖到 `config/blueprints/automation/woowtech/`
- 側邊欄管理面板，5 個分頁（燈光控制 / 場景循環 / 通知提醒 / 環境控制 / 設備控制）
- 顯示根據 WOOW 藍圖建立的自動化列表，支援啟用/停用切換
- 雙語介面（跟隨 HA 系統語言：English / 繁體中文）

---

### 方法二：HA UI 匯入

1. 開啟 Home Assistant → **設定** → **自動化與場景** → **藍圖**
2. 點擊右下角 **匯入藍圖**
3. 輸入藍圖的 GitHub Raw URL：
   ```
   https://github.com/WOOWTECH/Woow_ha_blueprint/blob/main/config/blueprints/automation/woowtech/<藍圖名稱>.yaml
   ```
4. 點擊 **預覽** → **匯入**

### 方法三：手動複製

1. 下載本倉庫：
   ```bash
   git clone https://github.com/WOOWTECH/Woow_ha_blueprint.git
   ```
2. 將藍圖 YAML 檔案複製到 HA 配置目錄：
   ```bash
   # 自動化藍圖
   cp config/blueprints/automation/woowtech/*.yaml \
      /path/to/ha/config/blueprints/automation/woowtech/

   # 腳本藍圖
   cp config/blueprints/script/woowtech/*.yaml \
      /path/to/ha/config/blueprints/script/woowtech/
   ```
3. 重啟 Home Assistant 或重新載入自動化

### 方法四：Docker / Podman 掛載

容器化部署時，掛載藍圖目錄：

```yaml
# docker-compose.yml
services:
  homeassistant:
    image: ghcr.io/home-assistant/home-assistant:stable
    volumes:
      - ./config:/config
    ports:
      - "8123:8123"
    restart: unless-stopped
```

---

## 截圖展示

### 藍圖庫

全部 20 個藍圖已載入 HA 藍圖面板：

<p align="center">
  <img src="docs/screenshots/03_blueprint_list_full.png" alt="藍圖庫" width="800"/>
</p>

### 自動化面板

17 個測試自動化，全部從藍圖建立，均為啟用狀態：

<p align="center">
  <img src="docs/screenshots/02_automations_list.png" alt="自動化面板" width="800"/>
</p>

### 區域與裝置

測試環境配置了 8 個區域，涵蓋常見智慧家庭空間：

<p align="center">
  <img src="docs/screenshots/05_areas_devices.png" alt="區域與裝置" width="800"/>
</p>

### 實體管理

1,124 個壓力測試實體，橫跨 15+ 個 domain（light、switch、climate、sensor、binary_sensor、cover、fan、scene、script、input_boolean、input_number、input_select、todo、calendar、media_player）：

<p align="center">
  <img src="docs/screenshots/04_entities_list.png" alt="實體列表" width="800"/>
</p>

### 開發者工具

實體狀態檢查與除錯：

<p align="center">
  <img src="docs/screenshots/06_developer_tools_states.png" alt="開發者工具" width="800"/>
</p>

### 系統資訊

<p align="center">
  <img src="docs/screenshots/10_system_info.png" alt="系統資訊" width="800"/>
</p>

---

## 測試驗證

### 三維度測試架構

本合集包含完整的三維度測試框架（`run_deep_test.py`），驗證每個藍圖共 315+ 個測試點。

#### D1 — 個別藍圖驗證（112 個測試）

獨立驗證每個藍圖：
- YAML 語法與架構合規性
- 輸入定義（名稱、選擇器、預設值、群組結構）
- 觸發配置（平台、entity_id、模式）
- 條件結構（時間、星期、全域條件）
- 動作正確性（服務呼叫、模板、條件判斷）
- 變數綁定（!input 引用）
- 模式宣告（single、restart、queued）

#### D2 — 跨藍圖一致性（182 個測試）

驗證 20 個藍圖間的模式一致性：
- 輸入命名慣例（全集合標準化）
- 通知模式（持久 + 推播雙通知）
- 條件過濾模式（時間窗口、星期、全域）
- Jinja 模板正確性
- 服務呼叫命名（現代 `action:` vs 舊版 `service:`）
- 錯誤處理模式

#### D3 — 整合與架構（19 個測試）

驗證合集整體性：
- 觸發類型覆蓋率
- 輸入群組一致性
- 模式分配適當性
- 通知開關可用性
- 跨藍圖功能一致性

### 測試結果

```
╔══════════════════════════════════════════════════════════╗
║             WOOW HA Blueprint — 深度測試                 ║
║              313 通過 / 0 失敗 / 2 警告                  ║
║                 通過率: 100.0%                           ║
╠══════════════════════════════════════════════════════════╣
║  D1 個別驗證:    112 通過 / 0 失敗 / 2 警告              ║
║  D2 一致性驗證:  182 通過 / 0 失敗 / 0 警告              ║
║  D3 整合驗證:     19 通過 / 0 失敗 / 0 警告              ║
╚══════════════════════════════════════════════════════════╝
```

> 剩餘 2 個警告為環境限制（非藍圖問題）。

### 執行測試

```bash
# 完整深度測試套件
python3 run_deep_test.py

# 只跑離線部分（不需要 Home Assistant，CI 跑的就是這個）
python3 run_deep_test.py --offline

# 基礎測試套件
python3 run_all_tests.py

# 藍圖單元測試
python3 test_blueprints.py
```

---

## 配置指南

### 藍圖輸入參數參考

所有藍圖使用一致的輸入參數命名慣例：

| 參數 | 類型 | 預設值 | 說明 |
|------|------|--------|------|
| `after_this_time` / `after_time` | time | `00:00:00` | 生效開始時間 |
| `before_this_time` / `before_time` | time | `23:59:59` | 生效結束時間 |
| `condition_weekday` | select (多選) | 全部 7 天 | 生效星期 |
| `global_conditions` | condition | `[]` | 使用者自定義額外條件 |
| `send_notify` | select | `y` 或 `n` | 啟用/停用通知 |
| `notify_title` | text | `""` | 自訂通知標題（支援 Jinja） |
| `notify_message` | text | `""` | 自訂通知內容（支援 Jinja） |

### Jinja 模板變數

通知模板中可使用的變數：

| 變數 | 說明 |
|------|------|
| `trigger.entity_id` | 觸發自動化的實體 |
| `trigger.from_state.state` | 變化前的狀態值 |
| `trigger.to_state.state` | 變化後的狀態值 |
| `now().strftime(...)` | 當前時間戳記 |
| `state_attr(entity, 'friendly_name')` | 實體友善名稱 |
| `area_name(entity)` | 區域名稱 |

---

## 更新紀錄

### v1.0.0 (2025-04-10)

**首次發佈 — 20 個藍圖**

- 18 個自動化藍圖，涵蓋 6 種觸發類型
- 2 個腳本藍圖（燈光循環、場景循環）
- 完整三維度測試套件（313 通過 / 100%）
- 全部藍圖標準化統一輸入命名（`condition_weekday`）
- 所有通知類藍圖加入 `send_notify` 開關
- 完整雙語文件（English + 繁體中文）
- 1,124 個壓力測試實體驗證

---

## 貢獻方式

1. Fork 本倉庫
2. 建立功能分支（`git checkout -b feature/new-blueprint`）
3. 將藍圖加入 `config/blueprints/automation/woowtech/` 或 `config/blueprints/script/woowtech/`
4. 遵循標準輸入群組模式（觸發 → 動作 → 時間條件 → 全域條件 → 通知）
5. 執行測試：`python3 run_deep_test.py`
6. 提交 Pull Request

---

## 支援

- **問題回報**: [GitHub Issues](https://github.com/WOOWTECH/Woow_ha_blueprint/issues)
- **作者**: WOOW TECH CO., LTD.（沃科技有限公司）
- **官網**: [woowtech.com](https://woowtech.com)

---

## 授權條款

本專案採用 MIT 授權 — 詳見 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  由 <strong>WOOW TECH CO., LTD.</strong> 用心打造
</p>
