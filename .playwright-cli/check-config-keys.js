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

      // Check /api/config keys
      var r4 = await fetch(base + '/api/config', {
        headers: { 'Authorization': 'Bearer ' + token }
      });
      var config = await r4.json();

      // Also try /api/services to check frontend service
      var r5 = await fetch(base + '/api/services', {
        headers: { 'Authorization': 'Bearer ' + token }
      });
      var services = await r5.json();
      var frontendService = services.find(function(s) { return s.domain === 'frontend'; });

      // Try calling reload_themes
      var r6 = await fetch(base + '/api/services/frontend/reload_themes', {
        method: 'POST',
        headers: {
          'Authorization': 'Bearer ' + token,
          'Content-Type': 'application/json'
        },
        body: '{}'
      });
      var reloadResult = await r6.text();

      // Check config again after reload
      var r7 = await fetch(base + '/api/config', {
        headers: { 'Authorization': 'Bearer ' + token }
      });
      var config2 = await r7.json();

      return JSON.stringify({
        config_keys: Object.keys(config),
        has_themes: 'themes' in config,
        themes_type: typeof config.themes,
        themes_count: config.themes ? Object.keys(config.themes).length : 0,
        frontend_services: frontendService ? Object.keys(frontendService.services) : null,
        reload_status: r6.status,
        reload_result: reloadResult.substring(0, 100),
        after_reload_themes: config2.themes ? Object.keys(config2.themes).length : 0
      });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
