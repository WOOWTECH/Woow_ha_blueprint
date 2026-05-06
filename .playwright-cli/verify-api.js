async (page) => {
  // We're already on http://localhost:15133/... page from JS file navigation
  // Use the stored token to make API calls

  // 1. Verify JS file contains hamburger button code
  const jsCheck = await page.evaluate(async () => {
    const r = await fetch('/woow_blueprint_manager/woow-blueprint-panel.js');
    const text = await r.text();
    return {
      hasMenuToggle: text.includes('id="menu-toggle"'),
      hasHassToggleMenu: text.includes('hass-toggle-menu'),
      hasMenuBtnCSS: text.includes('.menu-btn {'),
      hasMdiMenu: text.includes('mdi:menu'),
      hasBubbles: text.includes('bubbles: true'),
      hasComposed: text.includes('composed: true'),
      hasAriaLabel: text.includes('aria-label="Toggle menu"'),
      has48px: text.includes('width: 48px'),
    };
  });

  // 2. Verify the panel is registered
  const panelCheck = await page.evaluate(async () => {
    const token = window._haToken;
    if (!token) return { error: 'no token' };
    const r = await fetch('/api/config', {
      headers: { 'Authorization': 'Bearer ' + token }
    });
    const config = await r.json();

    // Also check panels
    const r2 = await fetch('/api/panels', {
      headers: { 'Authorization': 'Bearer ' + token }
    });
    const panels = await r2.json();
    const woow = panels['woow-blueprints'];

    return {
      haVersion: config.version,
      panelExists: !!woow,
      panelTitle: woow ? woow.title : null,
      panelComponent: woow ? woow.component_name : null,
    };
  });

  return JSON.stringify({ jsCheck, panelCheck }, null, 2);
}
