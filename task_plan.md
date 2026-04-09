# Task Plan: HA Blueprint 全面測試

## Goal
對 20 個 WOOWTECH HA Blueprint 進行商用企業部署等級的全面測試

## Phases

### Phase 1: 測試基礎建設 `complete`
- [x] 建立 HA 環境 (port 15123)
- [x] 建立 admin/admin 帳號
- [x] 載入 20 個 Blueprint
- [x] 建立 1,124 個測試實體
- [x] Code Review 報告

### Phase 2: Round 1 — 基礎功能驗證 `complete`
- [x] 2.1 驗證全部 20 Blueprint 可建立實例 (file-based + reload API)
- [x] 2.2 基本觸發測試 — 狀態變化觸發 (12/12)
- [x] 2.3 Trace 驗證 — 5 automations confirmed triggered
- [x] 2.4 Script Blueprint 執行測試 (2/2)
- [x] 2.5 Frontend/API 驗證 (HA 2026.1.3, 159 components, 20 blueprints)

### Phase 3: Round 2 — 邊界與多實體測試 `complete`
- [x] 3.1 多實體選擇 (50 lights, 30 switches, 20 scenes)
- [x] 3.2 Unavailable/Unknown 狀態測試 (4/4 stable)
- [x] 3.3 Global Conditions 測試 (time + weekday + night window)
- [x] 3.4 Greenhouse 寬閾值測試

### Phase 4: Round 3 — 壓力與企業級測試 `complete`
- [x] 4.1 100 實體大規模自動化 (5 configs, all loaded)
- [x] 4.2 高頻連續觸發 (20x motion, 20x temp, 10x switches)
- [x] 4.3 並行自動化衝突測試 (15 simultaneous triggers)
- [x] 4.4 壓力後健康檢查 (API, entities, automations, template engine)

### Phase 5: 報告與收尾 `complete`
- [x] 5.1 整理測試結果 → progress.md
- [x] 5.2 整理發現 → findings.md
- [x] 5.3 最終報告

## Final Results
- **90/91 tests passed (98.9%)**
- **1 known issue**: calendar_trigger_things unavailable (no calendar entity in demo)
- **0 crashes, 0 data loss, 0 stability issues**

## Errors Encountered
| Error | Attempt | Resolution |
|-------|---------|------------|
| 0 automations created (v2) | 1 | configuration.yaml 缺少 `automation: !include automations.yaml` |
| Wrong blueprint input names (v2) | 1 | 研究 blueprint YAML 取得正確參數名 → v3 |
| calendar blueprint unavailable | - | Known: demo integration 不含 calendar entity |
| test_verify_automation leftover | - | 測試用殘留，已記錄為 known issue |
