async (page) => {
  // Login and get token
  const token = await page.evaluate(async () => {
    // Start login flow
    const r1 = await fetch('/auth/login_flow', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        client_id: 'http://localhost:15133/',
        handler: ['homeassistant', null],
        redirect_uri: 'http://localhost:15133/'
      })
    });
    const flow = await r1.json();

    // Submit credentials
    const r2 = await fetch('/auth/login_flow/' + flow.flow_id, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username: 'admin', password: 'admin', client_id: 'http://localhost:15133/' })
    });
    const auth = await r2.json();

    // Exchange code for token
    const r3 = await fetch('/auth/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: 'grant_type=authorization_code&code=' + auth.result + '&client_id=http%3A%2F%2Flocalhost%3A15133%2F'
    });
    const tokenData = await r3.json();
    return tokenData.access_token;
  });

  // Check panels API
  const panelInfo = await page.evaluate(async (tk) => {
    const r = await fetch('/api/panels', {
      headers: { 'Authorization': 'Bearer ' + tk }
    });
    const panels = await r.json();
    const woow = panels['woow-blueprints'];
    return {
      panelExists: !!woow,
      panelTitle: woow ? woow.title : null,
      panelComponent: woow ? woow.component_name : null,
      panelUrlPath: woow ? woow.url_path : null,
    };
  }, token);

  return JSON.stringify(panelInfo, null, 2);
}
