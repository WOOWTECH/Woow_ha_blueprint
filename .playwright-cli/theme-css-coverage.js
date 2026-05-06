async (page) => {
  const result = await page.evaluate(async () => {
    try {
      var base = 'http://localhost:15133';
      var cid = base + '/';

      // Login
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

      // Get themes with full definitions via WebSocket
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

      // CSS variables used by WOOW Blueprint Manager panel
      var panelVars = [
        'primary-color', 'primary-text-color', 'secondary-text-color',
        'secondary-background-color', 'divider-color', 'sidebar-icon-color',
        'ha-card-background', 'card-background-color', 'ha-card-box-shadow',
        'success-color', 'error-color'
      ];

      // HA global UI variables
      var globalVars = [
        'sidebar-background-color', 'sidebar-text-color', 'sidebar-icon-color',
        'sidebar-selected-icon-color', 'app-header-background-color',
        'app-header-text-color', 'primary-background-color'
      ];

      // Filter usable themes
      var themeNames = Object.keys(themesData).filter(function(n) {
        return n.indexOf('Common Base') === -1;
      });

      // Analyze each theme
      var perTheme = [];
      var panelVarMatrix = {};
      panelVars.forEach(function(v) { panelVarMatrix[v] = { defined: 0, missing: 0 }; });
      var globalVarMatrix = {};
      globalVars.forEach(function(v) { globalVarMatrix[v] = { defined: 0, missing: 0 }; });

      for (var i = 0; i < themeNames.length; i++) {
        var name = themeNames[i];
        var themeObj = themesData[name] || {};
        var themeKeys = Object.keys(themeObj);

        // Check panel vars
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

        // Check global vars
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

      // Summary stats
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
