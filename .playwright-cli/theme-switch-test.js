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

      // Get all themes via WebSocket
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

      // Filter out internal base themes
      var themeNames = Object.keys(themes).filter(function(n) {
        return n.indexOf('Common Base') === -1;
      });

      // Test switching each theme in light and dark mode
      var results = [];
      for (var i = 0; i < themeNames.length; i++) {
        var name = themeNames[i];
        var entry = { name: name, light: false, dark: false };

        // Set light mode
        var r4 = await fetch(base + '/api/services/frontend/set_theme', {
          method: 'POST',
          headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: name, mode: 'light' })
        });
        entry.light = (r4.status === 200);
        entry.light_status = r4.status;

        // Set dark mode
        var r5 = await fetch(base + '/api/services/frontend/set_theme', {
          method: 'POST',
          headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: name, mode: 'dark' })
        });
        entry.dark = (r5.status === 200);
        entry.dark_status = r5.status;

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
        failures: failed,
        all_results: results
      });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
