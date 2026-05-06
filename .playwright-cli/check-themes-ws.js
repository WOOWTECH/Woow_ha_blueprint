async (page) => {
  const result = await page.evaluate(async () => {
    try {
      var base = 'http://localhost:15133';
      var cid = base + '/';

      // Login for token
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

      // Use WebSocket to get themes
      return await new Promise(function(resolve) {
        var ws = new WebSocket(base.replace('http', 'ws') + '/api/websocket');
        var msgId = 1;
        ws.onmessage = function(event) {
          var msg = JSON.parse(event.data);
          if (msg.type === 'auth_required') {
            ws.send(JSON.stringify({ type: 'auth', access_token: token }));
          } else if (msg.type === 'auth_ok') {
            // Request themes
            ws.send(JSON.stringify({ id: msgId++, type: 'frontend/get_themes' }));
          } else if (msg.type === 'result') {
            var themes = msg.result && msg.result.themes ? msg.result.themes : {};
            var defaultTheme = msg.result && msg.result.default_theme ? msg.result.default_theme : null;
            ws.close();
            resolve(JSON.stringify({
              success: true,
              total_themes: Object.keys(themes).length,
              theme_names: Object.keys(themes).sort(),
              default_theme: defaultTheme
            }));
          }
        };
        ws.onerror = function(e) {
          resolve(JSON.stringify({ error: 'ws error' }));
        };
        // Timeout fallback
        window.setTimeout(function() { resolve(JSON.stringify({ error: 'timeout' })); }, 10000);
      });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
