async (page) => {
  const resp = await page.evaluate(async () => {
    const r = await fetch('/auth/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: 'grant_type=authorization_code&code=09ebc19e90584784b248b7682b09ec3a&client_id=http%3A%2F%2Flocalhost%3A15133%2F'
    });
    const d = await r.json();
    if (d.access_token) {
      window._haToken = d.access_token;
      window._haRefresh = d.refresh_token;
    }
    return JSON.stringify({ token_type: d.token_type, expires: d.expires_in, has_token: !!d.access_token, error: d.error });
  });
  return resp;
}
