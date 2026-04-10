> **[⬆ 回到總覽](../../README_zh-TW.md)** | **YAML**: [`config/blueprints/script/woowtech/scene_loop.yaml`](../../config/blueprints/script/woowtech/scene_loop.yaml) | **獨立倉庫**: [WOOWTECH/HA_blueprint_scene_loop](https://github.com/WOOWTECH/HA_blueprint_scene_loop)

---

# 場景循環控制藍圖

統一的 Home Assistant 場景循環控制藍圖，支援兩種執行模式與循環功能。

## 功能特色

- **兩種執行模式**：依序執行、同時執行
- **循環功能**：支援 1-50 次循環執行
- **統一過渡時間**：所有場景使用相同的過渡效果

## 執行模式說明

| 模式 | 說明 |
|------|------|
| `sequential` | 依序執行場景，每個場景之間有固定間隔時間 |
| `simultaneous` | 同時啟動所有場景 |

## 安裝方式

### 方法一：透過 Home Assistant UI

1. 前往 **設定 > 自動化與場景 > 藍圖**
2. 點擊右下角 **「匯入藍圖」** 按鈕
3. 輸入藍圖 URL : https://github.com/WOOWTECH/HA_blueprint_scene_loop/blob/main/scene_loop.yaml

### 方法二：手動安裝

1. 將 `scene_loop.yaml` 複製到 Home Assistant 的 `config/blueprints/script/woowtech` 目錄
2. 重新載入藍圖或重啟 Home Assistant

## 使用說明

### 建立腳本

1. 前往 **設定 > 自動化與場景 > 藍圖**
2. 選擇 **「場景循環控制 / Scene Loop Control」**

### 參數設定

#### 場景設定
| 參數 | 說明 | 預設值 |
|------|------|--------|
| 場景清單 | 選擇要執行的場景（可多選） | 空 |

#### 執行模式
| 參數 | 說明 | 預設值 |
|------|------|--------|
| 執行模式 | 選擇場景執行方式 | sequential |

#### 時序設定
| 參數 | 說明 | 預設值 | 範圍 |
|------|------|--------|------|
| 過渡時間 | 場景啟動時的漸變過渡時間（秒） | 2 | 0-300 |
| 場景間隔時間 | 依序執行模式下的等待時間（秒），同時執行模式下無效 | 5 | 0-300 |

#### 循環設定
| 參數 | 說明 | 預設值 | 範圍 |
|------|------|--------|------|
| 循環次數 | 依序執行模式下的重複執行次數（同時執行模式下無效） | 1 | 1-50 |

## 使用範例

### 範例一：派對燈光效果

```yaml
# 快速切換多個場景
場景清單:
  - scene.party_red
  - scene.party_blue
  - scene.party_green
執行模式: sequential
過渡時間: 1
場景間隔時間: 2
循環次數: 20
```

### 範例二：電影模式快速切換

```yaml
# 同時啟動所有電影相關場景
場景清單:
  - scene.movie_lights
  - scene.movie_blinds
執行模式: simultaneous
過渡時間: 5
```

## 注意事項

1. **空場景清單**：如果沒有選擇任何場景，腳本不會執行任何動作
2. **循環次數**：僅適用於依序執行模式，同時執行模式下會忽略此設定
3. **過渡時間**：過長的過渡時間可能導致場景重疊
4. **腳本模式**：此藍圖使用 `restart` 模式，重複執行會中斷當前循環

## 故障排除

### 場景沒有執行
- 確認已選擇至少一個場景
- 確認場景實體存在且有效
- 檢查 Home Assistant 日誌是否有錯誤訊息

### 過渡效果不如預期
- 確認燈光設備支援過渡功能
- 檢查過渡時間是否設定正確

### 循環沒有完成
- 腳本可能被其他操作中斷
- 檢查是否有其他自動化干擾

## 版本資訊

- **版本**：1.0.0
- **作者**：WOOW TECH CO., LTD.
- **相容性**：Home Assistant 2024.1 以上

## 授權

MIT License
