> **[⬆ 回到總覽](../../README_zh-TW.md)** | **YAML**: [`config/blueprints/automation/woowtech/binary_sensor_trigger_things.yaml`](../../config/blueprints/automation/woowtech/binary_sensor_trigger_things.yaml) | **獨立倉庫**: [WOOWTECH/HA_blueprint_binary_sensor_trigger_things](https://github.com/WOOWTECH/HA_blueprint_binary_sensor_trigger_things)

---

# 感應觸發多場景 / 多腳本 (整合版)

Home Assistant 自動化藍圖，讓感應器觸發時自動執行多個 Scene 和/或 Script。

## 功能特色

- **雙觸發模式（可同時啟用）**：
  - Off → On：感應到時執行（可設定持續時間）
  - On → Off：離開後延遲執行（Off 持續 X 秒）
- **獨立目標設定**：每種觸發模式可設定不同的 Scene / Script
- **統一選擇器**：Scene 和 Script 在同一個選擇器中選取
- **批次執行**：使用 `homeassistant.turn_on` 同時觸發多個目標
- **時間條件**：可設定執行時間範圍與生效星期
- **錯誤提示**：當啟用的模式未設定目標時，會顯示持久通知提醒

## 系統需求

- Home Assistant 2024.6.0 或更新版本

## 安裝方式

### 方式一：直接匯入

1. 前往 **設定** > **自動化與場景** > **藍圖**
2. 點擊 **匯入藍圖**
3. 輸入藍圖 URL： https://github.com/WOOWTECH/HA_blueprint_binary_sensor_trigger_things/blob/main/binary_sensor_trigger_things.yaml

### 方式二：手動安裝

1. 複製 `binary_sensor_trigger_things.yaml` 至 Home Assistant 的 `/config/blueprints/automation/` 目錄
2. 重新載入自動化或重啟 Home Assistant

## 使用說明

### 感應器設定

| 設定項目 | 說明 |
|---------|------|
| 感應器 | 選擇要監控的 Binary Sensor |

### 感應到時執行 (Off → On)

| 設定項目 | 說明 |
|---------|------|
| 啟用此觸發模式 | 開關：當感應器從 Off 變為 On 時觸發 |
| On 持續時間 | 感應器需保持 On 狀態多少秒後才觸發（0 = 立即觸發） |
| 目標 Scene / Script | 此模式觸發時要執行的 Scene 和/或 Script（可複選） |

### 離開後延遲執行 (On → Off)

| 設定項目 | 說明 |
|---------|------|
| 啟用此觸發模式 | 開關：當感應器保持 Off 指定時間後觸發 |
| Off 持續時間 | 感應器需保持 Off 狀態多少秒後才觸發 |
| 目標 Scene / Script | 此模式觸發時要執行的 Scene 和/或 Script（可複選） |

### 執行時間（選填）

| 設定項目 | 說明 |
|---------|------|
| 開始時間 | 自動化生效的開始時間（預設 00:00:00） |
| 結束時間 | 自動化生效的結束時間（預設 23:59:59） |
| 生效星期 | 選擇自動化在哪些星期生效（預設全部） |

## 觸發模式說明

### 感應到時執行 (Off → On)

當感應器從 `off` 變為 `on` 時觸發。可設定持續時間：
- **On 持續時間 = 0**：立即觸發
- **On 持續時間 > 0**：需保持 On 狀態指定秒數後才觸發

適用場景：
- 人來燈亮（立即觸發）
- 確認有人停留後才執行（延遲觸發）

### 離開後延遲執行 (On → Off)

當感應器保持 `off` 狀態達到指定秒數後才觸發。

適用場景：
- 人離開後關燈
- 無人偵測後啟動省電模式

## 使用範例

### 範例一：人來燈亮

- 感應器：`binary_sensor.living_room_motion`
- **Off → On 設定：**
  - 啟用此觸發模式：✓
  - On 持續時間：`0`（立即）
  - 目標 Scene / Script：`scene.living_room_bright`

### 範例二：人來燈亮 + 人走燈滅

- 感應器：`binary_sensor.living_room_motion`
- **Off → On 設定：**
  - 啟用此觸發模式：✓
  - On 持續時間：`0`
  - 目標 Scene / Script：`scene.living_room_bright`
- **On → Off 設定：**
  - 啟用此觸發模式：✓
  - Off 持續時間：`300`（5 分鐘）
  - 目標 Scene / Script：`scene.living_room_off`

### 範例三：混合使用 Scene 和 Script

- 感應器：`binary_sensor.entrance_motion`
- **Off → On 設定：**
  - 啟用此觸發模式：✓
  - On 持續時間：`0`
  - 目標 Scene / Script：
    - `scene.entrance_light_on`
    - `script.announce_welcome`

### 範例四：深夜模式 + 離開自動關燈

- 感應器：`binary_sensor.bedroom_motion`
- **Off → On 設定：**
  - 啟用此觸發模式：✓
  - On 持續時間：`0`
  - 目標 Scene / Script：`scene.night_light`
- **On → Off 設定：**
  - 啟用此觸發模式：✓
  - Off 持續時間：`120`（2 分鐘）
  - 目標 Scene / Script：`script.bedroom_lights_off`
- **執行時間：**
  - 開始時間：`22:00:00`
  - 結束時間：`06:00:00`

## 技術說明

### homeassistant.turn_on 服務

本藍圖使用 `homeassistant.turn_on` 服務來執行目標，此服務會：
1. 自動將 entity 依 domain 分組（scene、script）
2. 分別呼叫各 domain 的 turn_on 服務（scene.turn_on、script.turn_on）
3. 平行執行所有 domain 的呼叫，提升效率

這表示您可以在同一個選擇器中混合選擇 Scene 和 Script，系統會自動正確處理。

## 注意事項

1. **持續時間設定**：On/Off 持續時間設定永遠顯示在介面上（Home Assistant 不支援根據選項隱藏輸入欄位），但僅在對應的觸發模式啟用時生效。

2. **獨立目標設定**：每種觸發模式有獨立的目標設定，可針對不同觸發條件執行不同動作。

3. **單一執行模式**：此藍圖使用 `mode: single`，避免重複快速觸發造成的問題。若觸發時正在執行中，新的觸發會被忽略。

4. **最低版本要求**：需要 Home Assistant 2024.6.0 或更新版本以支援 `trigger_variables` 功能。

5. **錯誤檢查**：當啟用的觸發模式未設定任何目標時，會顯示持久通知提醒。

## 作者

WOOW TECH CO., LTD. - Matt

## 授權

MIT License
