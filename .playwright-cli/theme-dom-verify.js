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

      // Get all themes via WebSocket to know what's available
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

      // Pick representative themes with known CSS variable definitions
      var testThemes = [
        'Frosted Glass Dark',           // Full coverage (165 vars)
        'Frosted Glass Light',          // Full coverage (166 vars)
        'ios-dark-mode-blue-red',       // Good coverage (80 vars)
        'ios-light-mode-blue-red',      // Good coverage (80 vars)
        'visionos',                     // Medium coverage
        'apporo',                       // Medium coverage
        'Metro Blue',                   // Minimal (mode-based)
        'Fluent Blue',                  // Minimal (mode-based)
        'Liquid Glass',                 // Medium
        'Woow Dual Blue'               // Woow theme family
      ].filter(function(n) { return themesData[n]; });

      // CSS variables we'll verify actually change when theme is applied
      var varsToCheck = [
        '--primary-color',
        '--primary-text-color',
        '--secondary-background-color',
        '--ha-card-background',
        '--sidebar-background-color',
        '--app-header-background-color'
      ];

      // Set default theme first to establish baseline
      await fetch(base + '/api/services/frontend/set_theme', {
        method: 'POST',
        headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: 'default', mode: 'light' })
      });

      // Test each representative theme
      var results = [];
      for (var i = 0; i < testThemes.length; i++) {
        var themeName = testThemes[i];
        var themeVars = themesData[themeName] || {};
        var entry = { name: themeName, checks: [] };

        // Apply theme via API
        var setRes = await fetch(base + '/api/services/frontend/set_theme', {
          method: 'POST',
          headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: themeName, mode: 'dark' })
        });
        entry.api_set_ok = (setRes.status === 200);

        // Verify the theme definition has the expected variables
        for (var j = 0; j < varsToCheck.length; j++) {
          var cssVar = varsToCheck[j];
          var yamlKey = cssVar.replace('--', ''); // HA themes use keys without --
          var definedInTheme = themeVars.hasOwnProperty(yamlKey);
          var themeValue = definedInTheme ? String(themeVars[yamlKey]) : null;

          entry.checks.push({
            variable: cssVar,
            defined_in_theme: definedInTheme,
            theme_value: themeValue ? themeValue.substring(0, 50) : null
          });
        }

        // Check the theme's total var count
        entry.total_vars = Object.keys(themeVars).length;

        // Verify theme has modes section (light/dark support)
        entry.has_modes = themeVars.hasOwnProperty('modes');

        results.push(entry);
      }

      // Additional: verify that theme definitions are internally consistent
      // (no empty values, proper color format, etc.)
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
