> **[⬆ 回到總覽](../../README_zh-TW.md)** | **YAML**: [`config/blueprints/automation/woowtech/switch_trigger_things.yaml`](../../config/blueprints/automation/woowtech/switch_trigger_things.yaml) | **獨立倉庫**: [WOOWTECH/HA_blueprint_switch_trigger_things](https://github.com/WOOWTECH/HA_blueprint_switch_trigger_things)

---

# 多切開關執行場景／腳本 Blueprint

[English](README_EN.md)

## 概述

此 Home Assistant 自動化 Blueprint 讓您可以使用一個或多個開關來觸發場景（Scene）和腳本（Script）的執行。支援時間條件、星期篩選以及自訂全域條件。

## 功能特色

- **多開關觸發**：可同時監控多個開關實體
- **場景／腳本合併執行**：單一選擇器同時支援 Scene 和 Script
- **時間條件**：設定自動化執行的時間範圍
- **星期篩選**：指定哪些星期幾可以觸發
- **全域條件**：支援自訂額外條件邏輯

## 安裝方式

### 方法一：手動安裝

1. 複製 `switch_trigger_things.yaml` 到您的 Home Assistant 設定目錄：
   ```
   /config/blueprints/automation/woowtech/switch_trigger_things.yaml
   ```

2. 重新載入自動化或重啟 Home Assistant

### 方法二：透過 UI 匯入

1. 進入 **設定** → **自動化與場景** → **Blueprint**
2. 點擊 **匯入 Blueprint**
3. 貼上 Blueprint 檔案的 URL : https://github.com/WOOWTECH/HA_blueprint_switch_trigger_things/blob/main/switch_trigger_things.yaml

## 設定說明

### 觸發開關 (必填)

| 欄位 | 說明 |
|------|------|
| 開關實體 | 選擇一個或多個 switch 實體作為觸發來源 |

### 執行場景／腳本 (必填)

| 欄位 | 說明 |
|------|------|
| 目標 Scene / Script | 選擇要執行的場景或腳本，可複選 |

### 執行時間 (選填)

| 欄位 | 預設值 | 說明 |
|------|--------|------|
| 開始時間 | 00:00:00 | 自動化生效的開始時間 |
| 結束時間 | 23:59:59 | 自動化生效的結束時間 |
| 生效星期 | 全部 | 選擇哪些星期幾可以觸發 |

### Global Conditions (選填)

| 欄位 | 說明 |
|------|------|
| 額外全域條件 | 自訂額外的條件邏輯（使用 Home Assistant 條件編輯器）|

## 使用範例

### 範例一：客廳開關控制燈光場景

設定：
- **觸發開關**：`switch.living_room_switch`
- **目標 Scene / Script**：`scene.living_room_bright`, `scene.living_room_dim`

當客廳開關狀態變化時，會同時啟動設定的燈光場景。

### 範例二：夜間模式自動化

設定：
- **觸發開關**：`switch.bedroom_switch`
- **目標 Scene / Script**：`script.night_mode`
- **開始時間**：22:00:00
- **結束時間**：06:00:00
- **生效星期**：全部

只在晚上 10 點到早上 6 點之間，臥室開關觸發時才執行夜間模式腳本。

### 範例三：搭配全域條件

設定：
- **觸發開關**：`switch.garage_door_switch`
- **目標 Scene / Script**：`script.security_check`
- **全域條件**：當 `binary_sensor.vacation_mode` 為 `on` 時

只有在度假模式開啟時，車庫門開關才會觸發安全檢查腳本。

## 技術細節

- **執行模式**：single（單一實例）
- **服務呼叫**：使用 `homeassistant.turn_on` 統一處理 Scene 和 Script
- **觸發方式**：監控開關實體的狀態變化

## 從舊版本升級

如果您之前使用的版本有分開的場景和腳本選擇器，請注意：

1. 新版本將場景和腳本合併到單一選擇器
2. 已移除通知功能
3. 需要重新建立使用此 Blueprint 的自動化

## 作者

**WOOW TECH CO., LTD.**
