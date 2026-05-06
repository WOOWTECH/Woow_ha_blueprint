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
      var td = await r3.json();
      var token = td.access_token;

      // Use WebSocket to get panels
      var panelsData = await new Promise(function(resolve) {
        var ws = new WebSocket(base.replace('http', 'ws') + '/api/websocket');
        var msgId = 1;
        ws.onmessage = function(event) {
          var msg = JSON.parse(event.data);
          if (msg.type === 'auth_required') {
            ws.send(JSON.stringify({ type: 'auth', access_token: token }));
          } else if (msg.type === 'auth_ok') {
            ws.send(JSON.stringify({ id: msgId++, type: 'get_panels' }));
          } else if (msg.type === 'result') {
            ws.close();
            resolve(msg.result || {});
          }
        };
        ws.onerror = function() { resolve({}); };
        window.setTimeout(function() { resolve({}); }, 10000);
      });

      var allKeys = Object.keys(panelsData);
      var woowKeys = allKeys.filter(function(k) {
        return k.indexOf('woow') !== -1;
      });

      var panelInfo = null;
      var panelUrl = null;
      for (var i = 0; i < woowKeys.length; i++) {
        panelInfo = panelsData[woowKeys[i]];
        if (panelInfo && panelInfo.config && panelInfo.config.url) {
          panelUrl = panelInfo.config.url;
        }
      }

      // Try to fetch the JS file
      var jsChecks = {};
      if (panelUrl) {
        var jsResp = await fetch(base + panelUrl, {
          headers: { 'Authorization': 'Bearer ' + token }
        });
        jsChecks.fetch_status = jsResp.status;
        if (jsResp.ok) {
          var js = await jsResp.text();
          jsChecks.js_length = js.length;
          jsChecks.has_menu_btn = js.indexOf('menu-btn') !== -1;
          jsChecks.has_menu_toggle = js.indexOf('menu-toggle') !== -1;
          jsChecks.has_hass_toggle_menu = js.indexOf('hass-toggle-menu') !== -1;
          jsChecks.has_mdi_menu = js.indexOf('mdi:menu') !== -1;
          jsChecks.has_header = js.indexOf('class="header"') !== -1;
          jsChecks.has_composed_true = js.indexOf('composed: true') !== -1;
          jsChecks.has_bubbles_true = js.indexOf('bubbles: true') !== -1;
        }
      }

      return JSON.stringify({
        total_panels: allKeys.length,
        woow_panels: woowKeys,
        panel_info: panelInfo,
        panel_url: panelUrl,
        js_checks: jsChecks
      });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
