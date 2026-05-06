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

      // Fetch the panel JS directly
      var jsResp = await fetch(base + '/woow_blueprint_manager/woow-blueprint-panel.js', {
        headers: { 'Authorization': 'Bearer ' + token }
      });

      var result = { fetch_status: jsResp.status };

      if (jsResp.ok) {
        var js = await jsResp.text();
        result.js_length = js.length;
        result.has_menu_btn = js.indexOf('menu-btn') !== -1;
        result.has_menu_toggle = js.indexOf('menu-toggle') !== -1;
        result.has_hass_toggle_menu = js.indexOf('hass-toggle-menu') !== -1;
        result.has_mdi_menu = js.indexOf('mdi:menu') !== -1;
        result.has_header = js.indexOf('class="header"') !== -1;
        result.has_composed_true = js.indexOf('composed: true') !== -1;
        result.has_bubbles_true = js.indexOf('bubbles: true') !== -1;

        // Extract the header HTML section
        var headerStart = js.indexOf('<div class="header">');
        if (headerStart !== -1) {
          var headerEnd = js.indexOf('</div>', headerStart);
          if (headerEnd !== -1) {
            headerEnd = js.indexOf('</div>', headerEnd + 1);
            result.header_html = js.substring(headerStart, headerEnd + 6);
          }
        }

        // Extract the menu button event listener
        var menuListenerStart = js.indexOf('menu-toggle');
        if (menuListenerStart !== -1) {
          var snippetStart = Math.max(0, menuListenerStart - 100);
          var snippetEnd = Math.min(js.length, menuListenerStart + 300);
          result.menu_listener_context = js.substring(snippetStart, snippetEnd);
        }
      } else {
        result.error_body = await jsResp.text();
      }

      return JSON.stringify(result);
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
