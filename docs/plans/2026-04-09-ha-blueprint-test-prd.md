# PRD: HA Blueprint 全面測試計畫

## 產品需求文件 (Product Requirements Document)

| 項目 | 內容 |
|------|------|
| 產品名稱 | WOOWTECH HA Blueprint Suite |
| 版本 | v1.0 |
| 日期 | 2026-04-09 |
| 測試環境 | http://localhost:15123 (admin/admin) |
| 目標 | 商用企業部署應用等級品質驗證 |

---

## 1. 產品概述

WOOWTECH HA Blueprint Suite 是一套 20 個 Home Assistant Blueprint（18 automation + 2 script），涵蓋燈光控制、感應觸發、場景循環、氣候同步、通知推播等智慧家居自動化場景。本測試計畫的目標是確保每個 Blueprint 在企業部署規模下（1,124 個實體）穩定運行。

## 2. 測試目標

### 2.1 功能正確性 (Functional Correctness)
- 每個 Blueprint 能成功建立 Automation/Script 實例
- 觸發器正確觸發
- 動作正確執行
- 條件正確過濾

### 2.2 邊界情境 (Edge Cases)
- 空輸入 / 無效輸入
- 大量實體選擇（100+）
- 同時多個自動化觸發
- 實體狀態 unavailable/unknown 處理

### 2.3 壓力測試 (Stress Testing)
- 高頻觸發（秒級連續狀態變化）
- 並行自動化衝突
- 大量 entity 選擇效能

### 2.4 API 相容性 (API Compatibility)
- WebSocket API 建立自動化
- REST API 觸發/驗證
- 前端 UI 驗證

---

## 3. 測試範圍

### 3.1 Blueprint 分類與測試矩陣

| # | Blueprint | Domain | 關鍵測試面向 | 測試輪次 |
|---|-----------|--------|-------------|---------|
| 1 | adalight | automation | 時段切換、亮度控制、多燈同步 | 3 |
| 2 | adascene_single | automation | 定時觸發場景、global condition | 3 |
| 3 | adascene_multi | automation | 多時段觸發、10 slot 邊界 | 3 |
| 4 | binary_sensor_trigger_light | automation | PIR 觸發開燈、延時關燈 | 3 |
| 5 | binary_sensor_trigger_things | automation | 感應觸發場景/腳本 | 3 |
| 6 | calendar_trigger_things | automation | 日曆事件觸發 | 2 |
| 7 | entity_state_trigger_notify | automation | 狀態變化通知 | 3 |
| 8 | greenhouse | automation | 4 閾值遲滯控制 | 3 |
| 9 | light_sync_cover_and_fan | automation | 燈光同步窗簾/風扇比例 | 3 |
| 10 | scenes_loop_detail | automation | 場景循環詳細版 | 3 |
| 11 | scenes_loop_simple | automation | 場景循環簡易版 | 3 |
| 12 | switch_trigger_lights | automation | 多開關控制多燈 | 3 |
| 13 | switch_trigger_things | automation | 開關觸發場景/腳本 | 3 |
| 14 | sync_climate | automation | 多空調雙向同步 | 3 |
| 15 | time_pattern_simple | automation | 時間間隔觸發（秒版） | 3 |
| 16 | time_pattern_complex | automation | 時間間隔觸發（三合一） | 3 |
| 17 | todo_trigger_notify | automation | Todo 變化通知 | 2 |
| 18 | voice_trigger_things | automation | 語音觸發 | 2 |
| 19 | light_loop | script | 12 種燈光模式循環 | 3 |
| 20 | scene_loop | script | 場景循環控制 | 3 |

### 3.2 測試輪次定義

| 輪次 | 名稱 | 規模 | 重點 |
|------|------|------|------|
| Round 1 | 基礎功能驗證 | 單一實體 | Blueprint 建立 + 基本觸發 |
| Round 2 | 邊界與多實體 | 10-50 實體 | 邊界條件、多實體操作 |
| Round 3 | 壓力與企業級 | 100 實體 + 並行 | 高頻觸發、資源競爭 |

---

## 4. 測試方法

### 4.1 API 自動化測試 (WebSocket + REST)
- 通過 WebSocket API 建立 automation 實例
- 通過 REST API 觸發實體狀態變化
- 通過 API 驗證執行結果

### 4.2 前端 UI 驗證 (Browser/Chrome DevTools)
- 截圖驗證 Blueprint UI 表單
- 驗證 selector 過濾正確
- 驗證自動化列表顯示

### 4.3 日誌分析 (Log Analysis)
- 容器日誌即時監控
- 執行 trace 追蹤
- 錯誤與警告統計

---

## 5. 驗收標準

| 等級 | 標準 | 要求 |
|------|------|------|
| P0 | 所有 Blueprint 可成功匯入 | 20/20 |
| P0 | 所有 Blueprint 可建立實例 | 20/20 |
| P1 | 基本觸發測試通過率 | ≥ 95% |
| P1 | 邊界測試通過率 | ≥ 90% |
| P2 | 壓力測試無 crash | 0 crash |
| P2 | 前端 UI 無顯示異常 | 0 異常 |

---

## 6. 交付物

- [ ] 測試執行日誌 (`progress.md`)
- [ ] 問題發現記錄 (`findings.md`)
- [ ] 測試結果摘要報告
- [ ] 企業部署建議清單
