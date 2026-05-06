async (page) => {
  // Full login + token exchange
  const tokenResult = await page.evaluate(async () => {
    try {
      var base = 'http://localhost:15133';
      var cid = base + '/';

      // Step 1: Start flow
      var r1 = await fetch(base + '/auth/login_flow', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ client_id: cid, handler: ['homeassistant', null], redirect_uri: cid })
      });
      var flow = await r1.json();

      // Step 2: Submit credentials
      var r2 = await fetch(base + '/auth/login_flow/' + flow.flow_id, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'admin', password: 'admin', client_id: cid })
      });
      var auth = await r2.json();
      if (!auth.result) return { error: 'no auth code', auth: auth };

      // Step 3: Exchange for token
      var body = 'grant_type=authorization_code&code=' + auth.result + '&client_id=' + encodeURIComponent(cid);
      var r3 = await fetch(base + '/auth/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: body
      });
      var text = await r3.text();
      var tokenData;
      try { tokenData = JSON.parse(text); } catch(e) { return { error: 'token parse fail', text: text.substring(0, 100) }; }

      if (!tokenData.access_token) return { error: 'no access token', data: tokenData };

      // Step 4: Store tokens in localStorage for HA frontend
      var hassTokens = JSON.stringify({
        hassUrl: base,
        clientId: cid,
        refresh_token: tokenData.refresh_token,
        access_token: tokenData.access_token,
        token_type: 'Bearer',
        expires_in: tokenData.expires_in
      });
      localStorage.setItem('hassTokens', hassTokens);

      return { success: true };
    } catch (e) {
      return { error: e.message };
    }
  });

  console.log('Token result:', JSON.stringify(tokenResult));

  if (tokenResult.error) return tokenResult;

  // Navigate to panel page (try with no-wait since HA is heavy)
  page.setDefaultNavigationTimeout(0);
  page.goto('http://localhost:15133/woow-blueprints').catch(() => {});
  await page.waitForTimeout(15000);

  console.log('URL:', page.url());

  // Take screenshot
  await page.screenshot({ path: '/tmp/hamburger-final.png' }).catch(() => console.log('screenshot failed'));
  console.log('Screenshot attempted');

  // Check DOM
  const domCheck = await page.evaluate(() => {
    var ha = document.querySelector('home-assistant');
    if (!ha) return { step: 'no home-assistant' };
    if (!ha.shadowRoot) return { step: 'no ha shadow' };
    var main = ha.shadowRoot.querySelector('home-assistant-main');
    if (!main) return { step: 'no main' };
    if (!main.shadowRoot) return { step: 'no main shadow' };
    var pc = main.shadowRoot.querySelector('ha-panel-custom');
    if (!pc) return { step: 'no ha-panel-custom' };
    var sr = pc.shadowRoot;
    if (!sr) return { step: 'no panel-custom shadow' };
    var panel = sr.querySelector('woow-blueprint-panel');
    if (!panel) return { step: 'no woow-panel' };
    if (!panel.shadowRoot) return { step: 'no woow shadow' };
    var btn = panel.shadowRoot.getElementById('menu-toggle');
    var h1 = panel.shadowRoot.querySelector('h1');
    return {
      success: true,
      menuBtn: !!btn,
      icon: btn && btn.querySelector('ha-icon') ? btn.querySelector('ha-icon').getAttribute('icon') : null,
      title: h1 ? h1.textContent : null
    };
  }).catch(e => ({ error: e.message }));

  console.log('DOM CHECK:', JSON.stringify(domCheck, null, 2));
  return domCheck;
}
