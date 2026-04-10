> **[⬆ 回到總覽](../../README_zh-TW.md)** | **YAML**: [`config/blueprints/automation/woowtech/adascene_single.yaml`](../../config/blueprints/automation/woowtech/adascene_single.yaml)

---

# 定時觸發情境 - 單一時間版 (Scheduled Scene Trigger - Single Time)

Home Assistant 自動化藍圖，在每天的指定時間點自動執行場景 (Scene) 或腳本 (Script)。

## 功能特色

- **單一定時觸發**：設定一個每日觸發時間，簡單直覺
- **Scene / Script 混選**：在同一選擇器中混合選擇 Scene 和 Script（可複選）
- **批次執行**：使用 `homeassistant.turn_on` 同時觸發多個目標
- **星期篩選**：可指定僅在特定星期生效
- **全域條件**：可加入額外條件限制執行
- **空目標保護**：當目標為空時自動略過，不執行任何動作

## 安裝方式

### 方式一：直接匯入

1. 前往 **設定** > **自動化與場景** > **藍圖**
2. 點擊 **匯入藍圖**
3. 輸入藍圖 URL（請替換為實際 URL）：
   `https://github.com/WOOWTECH/HA_blueprint_adascene_single/blob/main/adascene_single.yaml`

### 方式二：手動安裝

1. 複製 `adascene_single.yaml` 至 Home Assistant 的 `/config/blueprints/automation/woowtech/` 目錄
2. 重新載入自動化或重啟 Home Assistant

## 使用說明

### 觸發時間

| 設定項目 | 預設值 | 說明 |
|---------|-------|------|
| 開始時間 | 08:00 | 每日觸發的時間點 |
| 要執行的 Scene / Script (可複選) | 空 | 選擇時間到達時要執行的場景和/或腳本 |

### 全域條件（選填）

| 設定項目 | 說明 |
|---------|------|
| 額外全域條件 | 可新增任意條件類型，為空時自動略過 |

### 生效星期（選填）

| 設定項目 | 預設值 | 說明 |
|---------|-------|------|
| 選擇星期 | 週一 ~ 週日（全選） | 選擇自動化在哪些星期生效 |

## 觸發方式說明

此藍圖使用 `platform: time` 觸發器。當設定的時間到達時：

1. 檢查全域條件與星期條件是否滿足
2. 判斷是否有設定目標實體
3. 若有目標，透過 `homeassistant.turn_on` 執行所有選取的 Scene / Script
4. 若目標為空，則不執行任何動作

## 使用範例

### 範例一：每天早上自動開燈

- 開始時間：`07:00`
- 目標：`scene.morning_wake_up`
- 生效星期：每天
- 效果：每天早上 7:00 自動啟動早安場景（開燈 + 開窗簾）

### 範例二：工作日下班回家模式

- 開始時間：`18:00`
- 目標：`script.welcome_home`
- 生效星期：週一 ~ 週五
- 效果：工作日傍晚 18:00 自動執行回家模式腳本

### 範例三：每晚全屋關燈

- 開始時間：`23:00`
- 目標：`scene.all_lights_off`, `script.lock_all_doors`
- 生效星期：每天
- 效果：每晚 23:00 關閉全屋燈光並鎖門

### 範例四：搭配全域條件使用

- 開始時間：`22:00`
- 目標：`scene.bedtime_mode`
- 全域條件：家中有人在家
- 效果：僅在有人在家時，22:00 自動啟動睡前模式

## 與多時間版 (adascene_multi) 的差異

| 比較項目 | 單一時間版 | 多時間版 |
|---------|----------|---------|
| 觸發時間 | 1 個 | 10 個 |
| 適用場景 | 簡單單一排程 | 全天多時段排程 |
| 設定複雜度 | 低 | 中 |
| 推薦場景 | 每天一個固定動作 | 全天情境自動切換 |

## 注意事項

1. **目標為空時不執行**：若未選取任何 Scene / Script，時間到達時不會執行任何動作。

2. **Scene / Script 混合使用**：目標選擇器支援同時選取 Scene 和 Script，系統會透過 `homeassistant.turn_on` 自動正確處理。

3. **單一執行模式**：此藍圖使用 `mode: single`，避免重複觸發造成的問題。

4. **全域條件處理**：當全域條件為空（未設定）時自動略過條件檢查；設定條件後需全部滿足才會執行。

5. **多個排程需求**：若需要一天中多個時間點觸發不同場景，建議使用多時間版 (adascene_multi) 藍圖，或建立多個此藍圖的自動化實例。

## 作者

WOOW TECH CO., LTD.

## 授權

MIT License
