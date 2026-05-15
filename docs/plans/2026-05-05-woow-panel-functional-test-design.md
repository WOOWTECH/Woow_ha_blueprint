# WOOW Blueprint Manager 面板功能驗證測試計畫

**日期：** 2026-05-05
**版本：** 1.0.0
**測試環境：** HA 2026.1.3 / Podman `ha-blueprint` / port 15133
**登入帳密：** admin / admin

---

## 目標

在 HA 測試環境中，針對 WOOW Blueprint Manager 面板進行全面操作驗證：

1. 面板起停（toggle）全部 18 個自動化，確認狀態實際改變
2. 透過 API 強制觸發全部 18 個自動化，驗證端到端效果
3. 面板「編輯」按鈕導航至 HA 原生編輯頁，確認藍圖參數正確
4. 所有驗證同時以 API 自動檢查 + 瀏覽器截圖留存

---

## 前置作業

| 步驟 | 內容 |
|------|------|
| P1 | 密碼改為 `admin`（`admin:admin` 登入） |
| P2 | 確認 Demo 整合已啟用，列出可用實體 |
| P3 | 補建 `calendar_trigger_things` 的自動化（第 18 個） |
| P4 | 確認面板能正確辨識全部 18 個自動化 |

---

## 測試腳本架構

```
Phase 0: 環境準備
  ├─ 改密碼為 admin
  ├─ 補建 calendar_trigger_things 自動化
  └─ 驗證面板能辨識 18 個自動化

Phase 1: Toggle 起停（18 個）
  └─ 對每個自動化：
      ├─ 導航到對應分類頁籤
      ├─ 找到該自動化的 toggle
      ├─ 關閉 → API 確認 state=off → 截圖
      └─ 開啟 → API 確認 state=on → 截圖

Phase 2: 端到端觸發（18 個）
  └─ 對每個自動化：
      ├─ 透過 REST API 觸發（automation.trigger 或模擬條件）
      ├─ 等待 2-3 秒
      ├─ API 檢查目標實體狀態變化
      └─ 瀏覽器截圖目標實體狀態

Phase 3: 編輯導航（5 個代表，每分類 1 個）
  └─ 對每個代表：
      ├─ 在面板點擊「編輯」
      ├─ 確認 URL 為 /config/automation/edit/{id}
      ├─ 確認頁面包含 woowtech/ 藍圖路徑
      └─ 截圖
```

---

## 觸發策略

| 藍圖 | 自動化 | 觸發方式 | 預期效果 |
|------|--------|----------|----------|
| adalight | DT-adalight | `automation.trigger` | 燈光亮度/色溫改變 |
| switch_trigger_lights | DT-sw-lights | 切換 switch → `switch.toggle` | demo light 跟隨切換 |
| binary_sensor_trigger_light | DT-pir-light | 修改 binary_sensor 狀態 | light on/off |
| scenes_loop_detail | DT-loop-detail | `automation.trigger` | 場景輪播執行 |
| scenes_loop_simple | DT-loop-simple | `automation.trigger` | 場景輪播執行 |
| adascene_multi | DT-adascene-multi | `automation.trigger` | 場景切換 |
| adascene_single | DT-adascene-single | `automation.trigger` | 場景套用 |
| entity_state_trigger_notify | DT-notify | 修改實體狀態 | notification 呼叫 |
| todo_trigger_notify | DT-todo-notify | 新增 todo 項目 | notification 呼叫 |
| greenhouse | DT-greenhouse | 修改溫度感測器值 | 目標設備動作 |
| sync_climate | DT-sync-climate | 修改 climate 設定 | 其他 climate 同步 |
| light_sync_cover_and_fan | DT-light-sync | 切換燈光 | cover/fan 跟隨 |
| switch_trigger_things | DT-sw-things | 切換 switch | 目標實體動作 |
| binary_sensor_trigger_things | DT-pir-things | 修改 sensor 狀態 | 目標實體動作 |
| calendar_trigger_things | DT-calendar | fire calendar event / `automation.trigger` | 目標實體動作 |
| time_pattern_trigger_things_simple | DT-timepattern-simple | `automation.trigger` | 定時動作執行 |
| time_pattern_trigger_things_complex | DT-timepattern-complex | `automation.trigger` | 定時動作執行 |
| voice_trigger_things | DT-voice | fire conversation event / `automation.trigger` | 目標實體動作 |

---

## 截圖命名規則

所有截圖存到 `docs/screenshots/`：

```
phase1-toggle-{blueprint}-off.png
phase1-toggle-{blueprint}-on.png
phase2-trigger-{blueprint}.png
phase3-edit-{category}.png
```

---

## 產出物

1. Playwright 測試腳本
2. 截圖證據（docs/screenshots/）
3. 測試結果 JSON
4. 中文測試報告（更新版）
