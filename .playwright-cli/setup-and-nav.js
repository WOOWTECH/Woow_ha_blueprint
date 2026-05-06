async (page) => {
  // Store token in hassTokens localStorage
  const tokenData = await page.evaluate(async () => {
    // Get the token that was stored
    const token = window._haToken;
    const refresh = window._haRefresh;
    if (!token) return 'no token in window';

    // Store in hassTokens format for HA frontend
    const hassTokens = {
      hassUrl: 'http://localhost:15133',
      clientId: 'http://localhost:15133/',
      refresh_token: refresh,
      access_token: token,
      token_type: 'Bearer',
      expires_in: 1800
    };
    localStorage.setItem('hassTokens', JSON.stringify(hassTokens));
    return 'tokens stored';
  });
  console.log('Token setup:', tokenData);

  // Navigate to HA panel
  page.setDefaultTimeout(0);
  page.setDefaultNavigationTimeout(0);

  // Fire and forget goto
  page.goto('http://localhost:15133/woow-blueprints', { waitUntil: 'domcontentloaded' }).catch(() => {});
  await page.waitForTimeout(20000);

  console.log('URL:', page.url());

  // Check for hamburger button in the HA shadow DOM
  const result = await page.evaluate(() => {
    // Navigate the shadow DOM tree
    const ha = document.querySelector('home-assistant');
    if (!ha || !ha.shadowRoot) return { step: 'no home-assistant element' };

    const main = ha.shadowRoot.querySelector('home-assistant-main');
    if (!main || !main.shadowRoot) return { step: 'no home-assistant-main' };

    const panelCustom = main.shadowRoot.querySelector('ha-panel-custom');
    if (!panelCustom) return { step: 'no ha-panel-custom' };

    // ha-panel-custom might have shadowRoot or not
    let panel;
    if (panelCustom.shadowRoot) {
      panel = panelCustom.shadowRoot.querySelector('woow-blueprint-panel');
    }
    if (!panel) {
      panel = panelCustom.querySelector('woow-blueprint-panel');
    }
    if (!panel) return { step: 'no woow-blueprint-panel' };
    if (!panel.shadowRoot) return { step: 'panel has no shadowRoot' };

    const menuBtn = panel.shadowRoot.getElementById('menu-toggle');
    const header = panel.shadowRoot.querySelector('.header');
    const h1 = header ? header.querySelector('h1') : null;
    const haIcon = menuBtn ? menuBtn.querySelector('ha-icon') : null;

    return {
      success: true,
      hasMenuButton: !!menuBtn,
      menuButtonTag: menuBtn ? menuBtn.tagName : null,
      menuButtonClass: menuBtn ? menuBtn.className : null,
      haIconValue: haIcon ? haIcon.getAttribute('icon') : null,
      headerChildCount: header ? header.children.length : 0,
      title: h1 ? h1.textContent : null,
    };
  });
  console.log('HAMBURGER CHECK:', JSON.stringify(result, null, 2));

  // Try screenshot
  await page.screenshot({ path: '/tmp/hamburger-final.png' }).catch(() => console.log('screenshot skipped'));

  return result;
}
