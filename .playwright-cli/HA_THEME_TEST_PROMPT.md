# HA 主題套件整合測試提示詞（完整版）

> 此提示詞用於在其他對話中測試/修復 Home Assistant 主題套件與自訂面板的整合。
> 將此提示詞複製到新的 Claude Code 對話中即可使用。

---

## 提示詞

```
你是 Home Assistant 主題套件整合測試專家。請使用 playwright-cli skill 對已部署的 HA 主題套件進行完整的自動化測試。

## 環境資訊

- Home Assistant: Docker 容器，port 15133（若不同請替換）
- 帳號: admin / admin（若不同請替換）
- 主題載入設定: configuration.yaml 中須有：
  ```yaml
  frontend:
    themes: !include_dir_merge_named themes
  ```
- 主題 YAML 檔案位於: config/themes/
- 靜態資源位於: config/www/

## 關鍵技術限制與解決方案

### Headless Chrome + HA SPA 限制
HA 的 SPA 前端在 headless Chrome 中 `page.goto()` 會無限期掛起（永遠不觸發 load 事件）。
**解決方案：API-only 策略**
1. 先導航到輕量端點：`playwright-cli open http://localhost:15133/auth/providers`
2. 所有操作透過 `playwright-cli run-code` 在 `page.evaluate()` 內使用 `fetch()` 和 `WebSocket` 完成

### 認證模式
```javascript
var base = 'http://localhost:15133';
var cid = base + '/';

// Step 1: 建立 login flow
var r1 = await fetch(base + '/auth/login_flow', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ client_id: cid, handler: ['homeassistant', null], redirect_uri: cid })
});
var flow = await r1.json();

// Step 2: 提交帳密
var r2 = await fetch(base + '/auth/login_flow/' + flow.flow_id, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ username: 'admin', password: 'admin', client_id: cid })
});
var auth = await r2.json();

// Step 3: 交換 token
var r3 = await fetch(base + '/auth/token', {
  method: 'POST',
  headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  body: 'grant_type=authorization_code&code=' + auth.result + '&client_id=' + encodeURIComponent(cid)
});
var tokenData = await r3.json();
var token = tokenData.access_token;
```

### 取得主題列表（必須用 WebSocket，REST API /api/config 不含主題）
```javascript
var themesData = await new Promise(function(resolve) {
  var ws = new WebSocket(base.replace('http', 'ws') + '/api/websocket');
  var msgId = 1;
  ws.onmessage = function(event) {
    var msg = JSON.parse(event.data);
    if (msg.type === 'auth_required') {
      ws.send(JSON.stringify({ type: 'auth', access_token: token }));
    } else if (msg.type === 'auth_ok') {
      ws.send(JSON.stringify({ id: msgId++, type: 'frontend/get_themes' }));
    } else if (msg.type === 'result') {
      ws.close();
      resolve(msg.result.themes || {});
    }
  };
  ws.onerror = function() { resolve({}); };
  window.setTimeout(function() { resolve({}); }, 10000);
});
```

### 切換主題 API
```javascript
await fetch(base + '/api/services/frontend/set_theme', {
  method: 'POST',
  headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
  body: JSON.stringify({ name: '主題名稱', mode: 'light' }) // 或 'dark'
});
```

## 測試計畫（4 個腳本）

### 腳本 1: theme-install-verify.js（主題安裝驗證）

**目的：** 確認所有主題被 HA 正確載入並註冊
**方法：** WebSocket `frontend/get_themes`
**驗證項目：**
- 主題總數是否符合預期
- 排除內部基底主題（名稱含 "Common Base"）
- 分類各主題家族
- 輸出: `{ total_themes, theme_names[], families{} }`

### 腳本 2: theme-switch-test.js（主題切換測試）

**目的：** 驗證每個主題能否成功切換到深色和淺色模式
**方法：** REST API `POST /api/services/frontend/set_theme`
**驗證項目：**
- 對每個主題分別呼叫 `mode: 'light'` 和 `mode: 'dark'`
- 檢查 HTTP status === 200
- 輸出: `{ total_themes, total_tests, passed_themes, pass_rate, failures[] }`

### 腳本 3: theme-css-coverage.js（CSS 變數覆蓋率分析）

**目的：** 分析主題對面板和全域 UI 的 CSS 變數覆蓋率
**方法：** 解析 WebSocket 回傳的主題定義，比對已知的 CSS 變數清單

**面板使用的 11 個 CSS 變數（WOOW Blueprint Manager Panel）：**
- primary-color
- primary-text-color
- secondary-text-color
- secondary-background-color
- divider-color
- sidebar-icon-color
- ha-card-background
- card-background-color
- ha-card-box-shadow
- success-color
- error-color

**全域 HA UI 使用的 7 個 CSS 變數：**
- sidebar-background-color
- sidebar-text-color
- sidebar-icon-color
- sidebar-selected-icon-color
- app-header-background-color
- app-header-text-color
- primary-background-color

**注意：** HA 主題 YAML 中的 key 不帶 `--` 前綴，但在 CSS 中使用時帶 `--`。
例如 YAML 中 `primary-color: #03a9f4` → CSS 中 `var(--primary-color)`

**輸出：** `{ avg_panel_coverage, avg_global_coverage, panel_var_matrix{}, per_theme[] }`

### 腳本 4: theme-dom-verify.js（DOM 層級驗證）

**目的：** 選取代表性主題，深入驗證 CSS 變數定義品質
**方法：** 對每個代表性主題檢查：
- API 切換是否成功
- 主題定義中是否包含目標 CSS 變數
- 變數值是否為有效的顏色格式
- 是否有空值
- 是否支援 `modes` 區塊（深淺色自動切換）

**代表性主題選取原則：**
- 完整型：Frosted Glass Dark/Light（165-166 vars）
- 良好型：iOS themes（80 vars）
- 中等型：VisionOS, Liquid Glass（115 vars）
- 極簡型：Metro, Fluent（16 vars，靠 modes 繼承）
- 專屬型：Woow Dual Blue（95 vars）

**輸出：** `{ tested_themes, all_api_set_ok, results[], quality_checks[] }`

## 執行流程

1. **開啟瀏覽器：**
   ```bash
   playwright-cli open http://localhost:15133/auth/providers
   ```

2. **依序執行 4 個腳本：**
   ```bash
   playwright-cli run-code --filename=.playwright-cli/theme-install-verify.js
   playwright-cli run-code --filename=.playwright-cli/theme-switch-test.js
   playwright-cli run-code --filename=.playwright-cli/theme-css-coverage.js
   playwright-cli run-code --filename=.playwright-cli/theme-dom-verify.js
   ```

3. **關閉瀏覽器：**
   ```bash
   playwright-cli close
   ```

## 腳本模板結構

所有腳本必須遵循此結構（因為 HA SPA 限制，一切操作都在 page.evaluate 內完成）：

```javascript
async (page) => {
  const result = await page.evaluate(async () => {
    try {
      var base = 'http://localhost:15133';
      var cid = base + '/';

      // --- 認證 ---
      // (上面的認證模式代碼)

      // --- 取得主題資料（WebSocket） ---
      // (上面的 WebSocket 代碼)

      // --- 測試邏輯 ---
      // 你的測試代碼...

      return JSON.stringify({ /* 結果 */ });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
```

**重要限制：**
- 不能用 ES6 語法（箭頭函式、const/let 在某些 sandbox 中有問題），建議用 var 和 function
- 不能用 `setTimeout` 全域函式，要用 `window.setTimeout`
- 不能從 `about:blank` 發 fetch（CORS），必須先導航到同源端點
- WebSocket URL 用 `ws://` 不是 `http://`

## 如何適配你的自訂面板

如果你要測試自己的面板（非 WOOW Blueprint Manager），修改 theme-css-coverage.js 中的 `panelVars` 陣列：

1. 在你的面板 JS/CSS 中搜尋所有 `var(--` 引用
2. 提取所有使用的 CSS 變數名稱（去掉 `--` 前綴）
3. 替換 `panelVars` 陣列

範例 — 你的面板使用了：
```css
color: var(--primary-color, #03a9f4);
background: var(--ha-card-background, #fff);
border: 1px solid var(--divider-color, #e0e0e0);
```
則 `panelVars` 應為：
```javascript
var panelVars = ['primary-color', 'ha-card-background', 'divider-color'];
```

## 如何安裝主題套件

如果主題尚未安裝，執行以下步驟：

```bash
# 1. Clone 主題 repo
git clone https://github.com/WOOWTECH/Woow_ha_theme.git /tmp/Woow_ha_theme

# 2. 複製主題檔案到 HA config
cp -r /tmp/Woow_ha_theme/themes/* /path/to/ha/config/themes/
cp -r /tmp/Woow_ha_theme/www/* /path/to/ha/config/www/

# 3. 確認 configuration.yaml 有主題載入設定
# frontend:
#   themes: !include_dir_merge_named themes

# 4. 重啟 HA
docker restart <container_name>
# 或
docker compose restart
```

## 預期結果判斷標準

| 測試 | PASS 條件 |
|---|---|
| 安裝驗證 | 主題總數 ≥ 預期數量 |
| 切換測試 | 100% 主題在 light+dark 模式都回 HTTP 200 |
| CSS 覆蓋率 | 報告覆蓋率即可，非 PASS/FAIL（因有 fallback） |
| DOM 驗證 | 所有代表性主題 API set OK + 零空值 |

## 常見問題排除

| 問題 | 原因 | 解決方案 |
|---|---|---|
| WebSocket 返回 0 主題 | themes 目錄未載入 | 檢查 configuration.yaml + 重啟 HA |
| /api/config 無主題 | 正常，此 API 不含主題 | 改用 WebSocket `frontend/get_themes` |
| page.goto() 掛起 | HA SPA 不觸發 load | 只導航到 /auth/providers 等輕量端點 |
| fetch() CORS 錯誤 | 從 about:blank 發請求 | 先 goto 同源端點 |
| setTimeout undefined | sandbox 限制 | 改用 window.setTimeout |
| 主題切換 HTTP 400 | 主題名稱錯誤 | 先用 WebSocket 取精確名稱 |
```

---

## 完整腳本代碼（可直接複製使用）

### theme-install-verify.js

```javascript
async (page) => {
  const result = await page.evaluate(async () => {
    try {
      var base = 'http://localhost:15133';
      var cid = base + '/';

      var r1 = await fetch(base + '/auth/login_flow', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ client_id: cid, handler: ['homeassistant', null], redirect_uri: cid })
      });
      var flow = await r1.json();
      var r2 = await fetch(base + '/auth/login_flow/' + flow.flow_id, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'admin', password: 'admin', client_id: cid })
      });
      var auth = await r2.json();
      var r3 = await fetch(base + '/auth/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: 'grant_type=authorization_code&code=' + auth.result + '&client_id=' + encodeURIComponent(cid)
      });
      var tokenData = await r3.json();
      var token = tokenData.access_token;

      var themesData = await new Promise(function(resolve) {
        var ws = new WebSocket(base.replace('http', 'ws') + '/api/websocket');
        var msgId = 1;
        ws.onmessage = function(event) {
          var msg = JSON.parse(event.data);
          if (msg.type === 'auth_required') {
            ws.send(JSON.stringify({ type: 'auth', access_token: token }));
          } else if (msg.type === 'auth_ok') {
            ws.send(JSON.stringify({ id: msgId++, type: 'frontend/get_themes' }));
          } else if (msg.type === 'result') {
            ws.close();
            resolve(msg.result.themes || {});
          }
        };
        ws.onerror = function() { resolve({}); };
        window.setTimeout(function() { resolve({}); }, 10000);
      });

      var allNames = Object.keys(themesData).sort();
      var usableNames = allNames.filter(function(n) { return n.indexOf('Common Base') === -1; });

      var families = {};
      usableNames.forEach(function(name) {
        var family = 'Other';
        var n = name.toLowerCase();
        if (n.indexOf('woow') !== -1) family = 'Woow';
        else if (n.indexOf('ios') !== -1) family = 'iOS';
        else if (n.indexOf('frosted') !== -1 || n.indexOf('glass') !== -1) family = 'Frosted Glass';
        else if (n.indexOf('vision') !== -1 || n.indexOf('liquid') !== -1) family = 'VisionOS/Liquid Glass';
        else if (n.indexOf('metro') !== -1 || n.indexOf('fluent') !== -1) family = 'Metro/Fluent';
        else if (n.indexOf('google') !== -1) family = 'Google';
        else if (n.indexOf('apporo') !== -1) family = 'Apporo';
        if (!families[family]) families[family] = [];
        families[family].push(name);
      });

      return JSON.stringify({
        success: true,
        total_all: allNames.length,
        total_usable: usableNames.length,
        internal_base: allNames.length - usableNames.length,
        theme_names: usableNames,
        families: families,
        family_counts: Object.keys(families).reduce(function(acc, k) { acc[k] = families[k].length; return acc; }, {})
      });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
```

### theme-switch-test.js

```javascript
async (page) => {
  const result = await page.evaluate(async () => {
    try {
      var base = 'http://localhost:15133';
      var cid = base + '/';

      var r1 = await fetch(base + '/auth/login_flow', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ client_id: cid, handler: ['homeassistant', null], redirect_uri: cid })
      });
      var flow = await r1.json();
      var r2 = await fetch(base + '/auth/login_flow/' + flow.flow_id, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'admin', password: 'admin', client_id: cid })
      });
      var auth = await r2.json();
      var r3 = await fetch(base + '/auth/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: 'grant_type=authorization_code&code=' + auth.result + '&client_id=' + encodeURIComponent(cid)
      });
      var tokenData = await r3.json();
      var token = tokenData.access_token;

      var themes = await new Promise(function(resolve) {
        var ws = new WebSocket(base.replace('http', 'ws') + '/api/websocket');
        var msgId = 1;
        ws.onmessage = function(event) {
          var msg = JSON.parse(event.data);
          if (msg.type === 'auth_required') {
            ws.send(JSON.stringify({ type: 'auth', access_token: token }));
          } else if (msg.type === 'auth_ok') {
            ws.send(JSON.stringify({ id: msgId++, type: 'frontend/get_themes' }));
          } else if (msg.type === 'result') {
            ws.close();
            resolve(msg.result.themes || {});
          }
        };
        ws.onerror = function() { resolve({}); };
        window.setTimeout(function() { resolve({}); }, 10000);
      });

      var themeNames = Object.keys(themes).filter(function(n) {
        return n.indexOf('Common Base') === -1;
      });

      var results = [];
      for (var i = 0; i < themeNames.length; i++) {
        var name = themeNames[i];
        var entry = { name: name, light: false, dark: false };

        var r4 = await fetch(base + '/api/services/frontend/set_theme', {
          method: 'POST',
          headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: name, mode: 'light' })
        });
        entry.light = (r4.status === 200);

        var r5 = await fetch(base + '/api/services/frontend/set_theme', {
          method: 'POST',
          headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: name, mode: 'dark' })
        });
        entry.dark = (r5.status === 200);

        results.push(entry);
      }

      var passed = results.filter(function(r) { return r.light && r.dark; }).length;
      var failed = results.filter(function(r) { return !r.light || !r.dark; });

      return JSON.stringify({
        total_themes: themeNames.length,
        total_tests: themeNames.length * 2,
        passed_themes: passed,
        failed_themes: failed.length,
        pass_rate: Math.round(passed / themeNames.length * 100) + '%',
        failures: failed
      });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
```

### theme-css-coverage.js

```javascript
async (page) => {
  const result = await page.evaluate(async () => {
    try {
      var base = 'http://localhost:15133';
      var cid = base + '/';

      var r1 = await fetch(base + '/auth/login_flow', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ client_id: cid, handler: ['homeassistant', null], redirect_uri: cid })
      });
      var flow = await r1.json();
      var r2 = await fetch(base + '/auth/login_flow/' + flow.flow_id, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'admin', password: 'admin', client_id: cid })
      });
      var auth = await r2.json();
      var r3 = await fetch(base + '/auth/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: 'grant_type=authorization_code&code=' + auth.result + '&client_id=' + encodeURIComponent(cid)
      });
      var tokenData = await r3.json();
      var token = tokenData.access_token;

      var themesData = await new Promise(function(resolve) {
        var ws = new WebSocket(base.replace('http', 'ws') + '/api/websocket');
        var msgId = 1;
        ws.onmessage = function(event) {
          var msg = JSON.parse(event.data);
          if (msg.type === 'auth_required') {
            ws.send(JSON.stringify({ type: 'auth', access_token: token }));
          } else if (msg.type === 'auth_ok') {
            ws.send(JSON.stringify({ id: msgId++, type: 'frontend/get_themes' }));
          } else if (msg.type === 'result') {
            ws.close();
            resolve(msg.result.themes || {});
          }
        };
        ws.onerror = function() { resolve({}); };
        window.setTimeout(function() { resolve({}); }, 10000);
      });

      // *** 修改此處：替換為你面板使用的 CSS 變數 ***
      var panelVars = [
        'primary-color', 'primary-text-color', 'secondary-text-color',
        'secondary-background-color', 'divider-color', 'sidebar-icon-color',
        'ha-card-background', 'card-background-color', 'ha-card-box-shadow',
        'success-color', 'error-color'
      ];

      var globalVars = [
        'sidebar-background-color', 'sidebar-text-color', 'sidebar-icon-color',
        'sidebar-selected-icon-color', 'app-header-background-color',
        'app-header-text-color', 'primary-background-color'
      ];

      var themeNames = Object.keys(themesData).filter(function(n) {
        return n.indexOf('Common Base') === -1;
      });

      var perTheme = [];
      var panelVarMatrix = {};
      panelVars.forEach(function(v) { panelVarMatrix[v] = { defined: 0, missing: 0 }; });
      var globalVarMatrix = {};
      globalVars.forEach(function(v) { globalVarMatrix[v] = { defined: 0, missing: 0 }; });

      for (var i = 0; i < themeNames.length; i++) {
        var name = themeNames[i];
        var themeObj = themesData[name] || {};
        var themeKeys = Object.keys(themeObj);

        var panelCovered = [];
        var panelMissing = [];
        panelVars.forEach(function(v) {
          if (themeKeys.indexOf(v) !== -1) {
            panelCovered.push(v);
            panelVarMatrix[v].defined++;
          } else {
            panelMissing.push(v);
            panelVarMatrix[v].missing++;
          }
        });

        var globalCovered = [];
        var globalMissing = [];
        globalVars.forEach(function(v) {
          if (themeKeys.indexOf(v) !== -1) {
            globalCovered.push(v);
            globalVarMatrix[v].defined++;
          } else {
            globalMissing.push(v);
            globalVarMatrix[v].missing++;
          }
        });

        perTheme.push({
          name: name,
          total_vars: themeKeys.length,
          panel_coverage: panelCovered.length + '/' + panelVars.length,
          panel_missing: panelMissing,
          global_coverage: globalCovered.length + '/' + globalVars.length,
          global_missing: globalMissing
        });
      }

      var avgPanelCoverage = perTheme.reduce(function(sum, t) {
        return sum + parseInt(t.panel_coverage);
      }, 0) / perTheme.length;
      var avgGlobalCoverage = perTheme.reduce(function(sum, t) {
        return sum + parseInt(t.global_coverage);
      }, 0) / perTheme.length;

      return JSON.stringify({
        total_themes: themeNames.length,
        panel_vars_tested: panelVars.length,
        global_vars_tested: globalVars.length,
        avg_panel_coverage: Math.round(avgPanelCoverage * 10) / 10 + '/' + panelVars.length,
        avg_global_coverage: Math.round(avgGlobalCoverage * 10) / 10 + '/' + globalVars.length,
        panel_var_matrix: panelVarMatrix,
        global_var_matrix: globalVarMatrix,
        per_theme: perTheme
      });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
```

### theme-dom-verify.js

```javascript
async (page) => {
  const result = await page.evaluate(async () => {
    try {
      var base = 'http://localhost:15133';
      var cid = base + '/';

      var r1 = await fetch(base + '/auth/login_flow', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ client_id: cid, handler: ['homeassistant', null], redirect_uri: cid })
      });
      var flow = await r1.json();
      var r2 = await fetch(base + '/auth/login_flow/' + flow.flow_id, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'admin', password: 'admin', client_id: cid })
      });
      var auth = await r2.json();
      var r3 = await fetch(base + '/auth/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: 'grant_type=authorization_code&code=' + auth.result + '&client_id=' + encodeURIComponent(cid)
      });
      var tokenData = await r3.json();
      var token = tokenData.access_token;

      var themesData = await new Promise(function(resolve) {
        var ws = new WebSocket(base.replace('http', 'ws') + '/api/websocket');
        var msgId = 1;
        ws.onmessage = function(event) {
          var msg = JSON.parse(event.data);
          if (msg.type === 'auth_required') {
            ws.send(JSON.stringify({ type: 'auth', access_token: token }));
          } else if (msg.type === 'auth_ok') {
            ws.send(JSON.stringify({ id: msgId++, type: 'frontend/get_themes' }));
          } else if (msg.type === 'result') {
            ws.close();
            resolve(msg.result.themes || {});
          }
        };
        ws.onerror = function() { resolve({}); };
        window.setTimeout(function() { resolve({}); }, 10000);
      });

      // *** 修改此處：替換為你要測試的代表性主題名稱 ***
      var testThemes = [
        'Frosted Glass Dark',
        'Frosted Glass Light',
        'ios-dark-mode-blue-red',
        'ios-light-mode-blue-red',
        'visionos',
        'apporo',
        'Metro Blue',
        'Fluent Blue',
        'Liquid Glass',
        'Woow Dual Blue'
      ].filter(function(n) { return themesData[n]; });

      var varsToCheck = [
        '--primary-color',
        '--primary-text-color',
        '--secondary-background-color',
        '--ha-card-background',
        '--sidebar-background-color',
        '--app-header-background-color'
      ];

      await fetch(base + '/api/services/frontend/set_theme', {
        method: 'POST',
        headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: 'default', mode: 'light' })
      });

      var results = [];
      for (var i = 0; i < testThemes.length; i++) {
        var themeName = testThemes[i];
        var themeVars = themesData[themeName] || {};
        var entry = { name: themeName, checks: [] };

        var setRes = await fetch(base + '/api/services/frontend/set_theme', {
          method: 'POST',
          headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: themeName, mode: 'dark' })
        });
        entry.api_set_ok = (setRes.status === 200);

        for (var j = 0; j < varsToCheck.length; j++) {
          var cssVar = varsToCheck[j];
          var yamlKey = cssVar.replace('--', '');
          var definedInTheme = themeVars.hasOwnProperty(yamlKey);
          var themeValue = definedInTheme ? String(themeVars[yamlKey]) : null;
          entry.checks.push({
            variable: cssVar,
            defined_in_theme: definedInTheme,
            theme_value: themeValue ? themeValue.substring(0, 50) : null
          });
        }

        entry.total_vars = Object.keys(themeVars).length;
        entry.has_modes = themeVars.hasOwnProperty('modes');
        results.push(entry);
      }

      var qualityChecks = [];
      for (var k = 0; k < testThemes.length; k++) {
        var tName = testThemes[k];
        var tVars = themesData[tName] || {};
        var keys = Object.keys(tVars).filter(function(key) { return key !== 'modes'; });
        var emptyVals = keys.filter(function(key) { return !tVars[key] && tVars[key] !== 0; });
        var colorVars = keys.filter(function(key) {
          var val = String(tVars[key]);
          return val.indexOf('#') !== -1 || val.indexOf('rgb') !== -1 || val.indexOf('hsl') !== -1 || val.indexOf('var(') !== -1;
        });
        qualityChecks.push({
          name: tName,
          total_keys: keys.length,
          empty_values: emptyVals.length,
          color_values: colorVars.length,
          color_ratio: keys.length > 0 ? Math.round(colorVars.length / keys.length * 100) + '%' : 'N/A'
        });
      }

      return JSON.stringify({
        tested_themes: testThemes.length,
        all_api_set_ok: results.every(function(r) { return r.api_set_ok; }),
        results: results,
        quality_checks: qualityChecks
      });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
```
