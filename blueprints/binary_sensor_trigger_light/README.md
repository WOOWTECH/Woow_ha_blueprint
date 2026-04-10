> **[⬆ 回到總覽](../../README_zh-TW.md)** | **YAML**: [`config/blueprints/automation/woowtech/binary_sensor_trigger_light.yaml`](../../config/blueprints/automation/woowtech/binary_sensor_trigger_light.yaml)

---

# 感應開關燈 (Motion-Activated Light Control)

Home Assistant 自動化藍圖，透過二元感應器 (PIR / 人體偵測) 自動開關燈光或設備。

## 功能特色

- **感應開啟**：binary_sensor 偵測到人 (off -> on) 時自動開啟目標設備
- **逾時關閉**：偵測不到人持續指定秒數後 (on -> off + delay) 自動關閉設備
- **多設備支援**：可同時控制多個 light、switch、input_boolean 設備
- **可調超時**：無人持續時間可設定 0 ~ 1800 秒（最多 30 分鐘）
- **時間條件**：可設定生效時間範圍（開始時間 ~ 結束時間）
- **星期篩選**：可指定僅在特定星期生效
- **全域條件**：可加入額外條件（如僅在夜間或照度低於閾值時生效）

## 系統需求

- Home Assistant 2024.6.0 或更新版本

## 安裝方式

### 方式一：直接匯入

1. 前往 **設定** > **自動化與場景** > **藍圖**
2. 點擊 **匯入藍圖**
3. 輸入藍圖 URL：
   `https://github.com/WOOWTECH/HA_blueprint_binary_sensor_trigger_light/blob/main/binary_sensor_trigger_light.yaml`

### 方式二：手動安裝

1. 複製 `binary_sensor_trigger_light.yaml` 至 Home Assistant 的 `/config/blueprints/automation/woowtech/` 目錄
2. 重新載入自動化或重啟 Home Assistant

## 使用說明

### 感應器設定

| 設定項目 | 說明 |
|---------|------|
| 感應器 (Binary Sensor) | 選擇要監控的二元感應器（必填，domain: binary_sensor） |

### 無人持續時間

| 設定項目 | 預設值 | 說明 |
|---------|-------|------|
| 無人持續時間 (秒) | 60 | 感應器偵測不到人後，需持續多少秒才關閉設備（0 ~ 1800 秒） |

### 目標設備

| 設定項目 | 說明 |
|---------|------|
| 目標設備 | 選擇要控制的設備（必填，可複選，支援 light / switch / input_boolean） |

### 執行時間（選填）

| 設定項目 | 預設值 | 說明 |
|---------|-------|------|
| 開始時間 | 00:00:00 | 自動化生效的開始時間 |
| 結束時間 | 23:59:59 | 自動化生效的結束時間 |
| 生效星期 | 週一 ~ 週日（全選） | 選擇自動化在哪些星期生效 |

### 額外全域條件（選填）

| 設定項目 | 說明 |
|---------|------|
| 額外全域條件 | 可新增任意條件類型，如狀態條件、數值條件、範本條件、裝置條件等 |

## 觸發方式說明

### 感應到人 (Off -> On)

當 binary_sensor 從 `off` 變為 `on` 時（偵測到人），立即透過 `homeassistant.turn_on` 開啟所有目標設備。

### 無人逾時 (On -> Off + Delay)

當 binary_sensor 從 `on` 變為 `off`，且**持續保持 off 狀態達設定秒數**後，透過 `homeassistant.turn_off` 關閉所有目標設備。

若在等待期間感應器再次偵測到人（重新變為 on），則取消關閉動作。

## 使用範例

### 範例一：走廊感應燈

- 感應器：`binary_sensor.hallway_motion`
- 目標設備：`light.hallway_ceiling`
- 無人持續時間：`60` 秒
- 效果：有人經過自動亮燈，離開 60 秒後自動熄燈

### 範例二：廁所感應開燈 + 抽風扇

- 感應器：`binary_sensor.bathroom_occupancy`
- 目標設備：`light.bathroom`, `switch.bathroom_exhaust_fan`
- 無人持續時間：`300` 秒（5 分鐘）
- 效果：有人進入自動開燈開風扇，無人 5 分鐘後全部關閉

### 範例三：僅夜間感應開燈

- 感應器：`binary_sensor.front_door_motion`
- 目標設備：`light.porch`
- 無人持續時間：`120` 秒
- 執行時間：
  - 開始時間：`18:00:00`
  - 結束時間：`06:00:00`
- 效果：僅在晚間 18:00 到隔日 06:00 期間啟用感應開燈

### 範例四：搭配照度條件

- 感應器：`binary_sensor.living_room_motion`
- 目標設備：`light.living_room`
- 無人持續時間：`180` 秒
- 全域條件：照度低於 100 lux
- 效果：僅在環境光線不足時才感應開燈，白天光線充足時不觸發

## 注意事項

1. **感應器類型**：支援任何 domain 為 `binary_sensor` 的實體，包括 PIR 感應器、人體偵測器、門窗感應器等。

2. **目標設備類型**：支援 `light`、`switch`、`input_boolean` 三種 domain。使用 `homeassistant.turn_on` / `homeassistant.turn_off` 服務，系統會自動呼叫對應的 domain 服務。

3. **單一執行模式**：此藍圖使用 `mode: single`，避免重複觸發造成的問題。若觸發時正在執行中，新的觸發會被忽略。

4. **無人持續時間**：設定為 0 時，感應器一回到 off 就立即關閉設備。建議至少設定數秒以避免感應器短暫斷訊造成誤關。

5. **跨日時間範圍**：開始時間大於結束時間時（如 22:00 ~ 06:00），Home Assistant 會自動視為跨日時間範圍。

6. **全域條件**：條件為空時自動略過。可搭配照度感應器、天氣狀態、家庭成員在家狀態等條件使用。

## 作者

WOOW TECH CO., LTD. - Matt

## 授權

MIT License
