> **[⬆ 回到總覽](../../README_zh-TW.md)** | **YAML**: [`config/blueprints/automation/woowtech/adascene_multi.yaml`](../../config/blueprints/automation/woowtech/adascene_multi.yaml)

---

# 定時觸發情境 - 多時間版 (Scheduled Scene Trigger - Multi-Time)

Home Assistant 自動化藍圖，提供一天中最多 10 個時段各自觸發不同場景或腳本的多時間定時排程。

## 功能特色

- **10 個獨立時段**：夜間、凌晨、起床、早晨、白天、中午、下午、傍晚、晚上、睡前
- **個別目標設定**：每個時段可設定不同的 Scene 和/或 Script
- **彈性使用**：未設定目標的時段自動跳過，不需全部使用
- **Scene / Script 混選**：在同一選擇器中混合選擇 Scene 和 Script
- **批次執行**：使用 `homeassistant.turn_on` 同時觸發多個目標
- **星期篩選**：可指定僅在特定星期生效
- **全域條件**：可加入額外條件限制執行

## 安裝方式

### 方式一：直接匯入

1. 前往 **設定** > **自動化與場景** > **藍圖**
2. 點擊 **匯入藍圖**
3. 輸入藍圖 URL（請替換為實際 URL）：
   `https://github.com/WOOWTECH/HA_blueprint_adascene_multi/blob/main/adascene_multi.yaml`

### 方式二：手動安裝

1. 複製 `adascene_multi.yaml` 至 Home Assistant 的 `/config/blueprints/automation/woowtech/` 目錄
2. 重新載入自動化或重啟 Home Assistant

## 使用說明

### 10 個時段設定

每個時段皆包含兩個設定項目：開始時間與要執行的目標。

| 時段 | 圖示 | 預設時間 | 說明 |
|------|------|---------|------|
| 夜間模式 | mdi:sleep | 00:00 | 深夜時段 |
| 凌晨模式 | mdi:weather-night | 03:00 | 凌晨時段 |
| 起床模式 | mdi:bed-clock | 05:00 | 起床時段 |
| 早晨模式 | mdi:weather-sunset-up | 07:00 | 早晨時段 |
| 白天模式 | mdi:white-balance-sunny | 10:00 | 上午時段 |
| 中午模式 | mdi:weather-sunny | 12:00 | 中午時段 |
| 下午模式 | mdi:weather-sunny | 15:00 | 下午時段 |
| 傍晚模式 | mdi:weather-sunset-down | 18:00 | 傍晚時段 |
| 晚上模式 | mdi:theme-light-dark | 20:00 | 晚上時段 |
| 睡前模式 | mdi:weather-night | 22:00 | 睡前時段 |

### 每個時段的設定項目

| 設定項目 | 說明 |
|---------|------|
| 開始時間 | 該時段的觸發時間 |
| 要執行的 Scene / Script (可複選) | 選擇該時段到達時要執行的場景和/或腳本（可多選，預設為空） |

### 全域條件（選填）

| 設定項目 | 說明 |
|---------|------|
| 額外全域條件 | 可新增任意條件類型，為空時自動略過 |

### 生效星期（選填）

| 設定項目 | 預設值 | 說明 |
|---------|-------|------|
| 選擇星期 | 週一 ~ 週日（全選） | 選擇自動化在哪些星期生效 |

## 觸發方式說明

此藍圖設定 10 個 `platform: time` 觸發器，分別對應各時段的開始時間。當時間到達時：

1. 檢查全域條件與星期條件是否滿足
2. 判斷觸發的時段是否有設定目標實體
3. 若有目標，透過 `homeassistant.turn_on` 執行所有選取的 Scene / Script
4. 若該時段未設定任何目標，則自動略過不執行

## 使用範例

### 範例一：全天情境排程

- **起床 (05:00)**：`scene.morning_wake_up`（開燈 + 開窗簾）
- **白天 (10:00)**：`scene.daytime_bright`（全亮模式）
- **傍晚 (18:00)**：`scene.evening_warm`（暖光模式）
- **睡前 (22:00)**：`scene.bedtime_dim`（調暗助眠）
- **夜間 (00:00)**：`scene.all_lights_off`（全屋關燈）
- 其餘時段留空不使用

### 範例二：辦公室工作日排程

- **早晨 (07:00)**：`scene.office_morning`（開燈 + 開空調）
- **中午 (12:00)**：`script.lunch_break_mode`（午休模式）
- **下午 (13:00)**：`scene.office_afternoon`（恢復工作模式）
- **傍晚 (18:00)**：`scene.office_close`（關閉辦公設備）
- 生效星期：僅勾選週一至週五

### 範例三：搭配 adalight 使用

- 使用 adalight 藍圖管理燈光色溫與亮度
- 使用本藍圖在對應時段額外執行窗簾、音樂、空調等腳本
- **早晨 (07:00)**：`script.open_curtains`
- **傍晚 (18:00)**：`script.close_curtains`, `script.play_relaxing_music`
- **睡前 (22:00)**：`script.stop_music`, `script.set_ac_sleep_mode`

## 注意事項

1. **未設定的時段自動略過**：不需要使用全部 10 個時段，只需設定需要的時段即可，未設定目標的時段不會執行任何動作。

2. **Scene / Script 混合使用**：每個時段的目標選擇器支援同時選取 Scene 和 Script，系統會透過 `homeassistant.turn_on` 自動正確處理。

3. **單一執行模式**：此藍圖使用 `mode: single`，避免重複觸發造成的問題。

4. **全域條件處理**：當全域條件為空（未設定）時自動略過條件檢查；設定條件後需全部滿足才會執行。

5. **時段時間不需連續**：各時段的開始時間可根據需求自由調整，不要求連續或等間距。

## 作者

WOOW TECH CO., LTD.

## 授權

MIT License
