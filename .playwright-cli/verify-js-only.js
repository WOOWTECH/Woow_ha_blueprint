async (page) => {
  const result = await page.evaluate(async () => {
    try {
      var r = await fetch('http://localhost:15133/woow_blueprint_manager/woow-blueprint-panel.js');
      var jsText = await r.text();

      return JSON.stringify({
        hamburger: {
          hasMenuToggleId: jsText.indexOf('id="menu-toggle"') !== -1,
          hasHassToggleMenu: jsText.indexOf('hass-toggle-menu') !== -1,
          hasMenuBtnCSS: jsText.indexOf('.menu-btn {') !== -1,
          hasMdiMenu: jsText.indexOf('mdi:menu') !== -1,
          hasBubbles: jsText.indexOf('bubbles: true') !== -1,
          hasComposed: jsText.indexOf('composed: true') !== -1,
          hasAriaLabel: jsText.indexOf('aria-label') !== -1,
          has48pxSize: jsText.indexOf('width: 48px') !== -1,
          hasHoverState: jsText.indexOf('.menu-btn:hover') !== -1,
          hasIconSize24: jsText.indexOf('--mdc-icon-size: 24px') !== -1,
          hasRoundedBorder: jsText.indexOf('border-radius: 50%') !== -1,
          hasEventListener: jsText.indexOf('getElementById("menu-toggle")') !== -1
        }
      });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
