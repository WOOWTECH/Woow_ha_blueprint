async (page) => {
  const result = await page.evaluate(async () => {
    try {
      var baseUrl = 'http://localhost:15133';
      var clientId = baseUrl + '/';

      // Login flow
      var r1 = await fetch(baseUrl + '/auth/login_flow', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          client_id: clientId,
          handler: ['homeassistant', null],
          redirect_uri: clientId
        })
      });
      var flow = await r1.json();

      // Submit credentials
      var r2 = await fetch(baseUrl + '/auth/login_flow/' + flow.flow_id, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'admin', password: 'admin', client_id: clientId })
      });
      var auth = await r2.json();

      // Exchange code for token
      var r3 = await fetch(baseUrl + '/auth/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: 'grant_type=authorization_code&code=' + auth.result + '&client_id=' + encodeURIComponent(clientId)
      });
      var tokenData = await r3.json();
      var tk = tokenData.access_token;

      // Check panels API
      var r4 = await fetch(baseUrl + '/api/panels', {
        headers: { 'Authorization': 'Bearer ' + tk }
      });
      var panels = await r4.json();
      var woow = panels['woow-blueprints'];

      // Verify JS file
      var r5 = await fetch(baseUrl + '/woow_blueprint_manager/woow-blueprint-panel.js');
      var jsText = await r5.text();

      return JSON.stringify({
        panel: {
          exists: !!woow,
          title: woow ? woow.title : null,
          component: woow ? woow.component_name : null
        },
        hamburger: {
          hasMenuToggleId: jsText.indexOf('id="menu-toggle"') !== -1,
          hasHassToggleMenu: jsText.indexOf('hass-toggle-menu') !== -1,
          hasMenuBtnCSS: jsText.indexOf('.menu-btn {') !== -1,
          hasMdiMenu: jsText.indexOf('mdi:menu') !== -1,
          hasBubbles: jsText.indexOf('bubbles: true') !== -1,
          hasComposed: jsText.indexOf('composed: true') !== -1,
          hasAriaLabel: jsText.indexOf('aria-label') !== -1,
          has48pxSize: jsText.indexOf('width: 48px') !== -1,
          hasHoverState: jsText.indexOf('.menu-btn:hover') !== -1
        }
      });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
