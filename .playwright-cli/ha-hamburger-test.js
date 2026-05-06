async (page) => {
  page.setDefaultTimeout(60000);

  // Navigate to HA
  await page.goto('http://localhost:15133/', { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForTimeout(5000);

  const url = page.url();
  console.log('Current URL:', url);

  if (url.includes('auth')) {
    // Login through HA's shadow DOM
    // HA uses: ha-authorize > ha-auth-flow > ha-local-auth-flow
    const loginDone = await page.evaluate(async () => {
      await new Promise(r => setTimeout(r, 3000));

      const ha = document.querySelector('ha-authorize');
      if (!ha || !ha.shadowRoot) return 'no ha-authorize';

      const authFlow = ha.shadowRoot.querySelector('ha-auth-flow');
      if (!authFlow || !authFlow.shadowRoot) return 'no ha-auth-flow';

      const form = authFlow.shadowRoot.querySelector('ha-local-auth-flow');
      if (!form || !form.shadowRoot) return 'no ha-local-auth-flow';

      const sr = form.shadowRoot;

      // Find username input
      const usernameField = sr.querySelector('ha-textfield');
      if (!usernameField) return 'no username field';

      // Set username via property
      usernameField.value = 'admin';
      const uInput = usernameField.shadowRoot && usernameField.shadowRoot.querySelector('input');
      if (uInput) {
        uInput.value = 'admin';
        uInput.dispatchEvent(new Event('input', { bubbles: true, composed: true }));
      }

      // Find password input
      const passField = sr.querySelector('ha-password-field');
      if (!passField) return 'no password field';

      passField.value = 'admin';
      const pInput = passField.shadowRoot && passField.shadowRoot.querySelector('input');
      if (pInput) {
        pInput.value = 'admin';
        pInput.dispatchEvent(new Event('input', { bubbles: true, composed: true }));
      }

      await new Promise(r => setTimeout(r, 500));

      // Click submit
      const submitBtn = sr.querySelector('ha-button') || sr.querySelector('mwc-button') || sr.querySelector('button[type="submit"]');
      if (submitBtn) {
        submitBtn.click();
        return 'clicked submit';
      }
      return 'no submit button';
    });
    console.log('Login:', loginDone);

    // Wait for login to complete
    await page.waitForTimeout(8000);
    console.log('After login URL:', page.url());
  }

  // Navigate to panel
  await page.goto('http://localhost:15133/woow-blueprints', { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForTimeout(6000);
  console.log('Panel URL:', page.url());

  // Check for hamburger button in nested shadow DOM
  // HA structure: home-assistant > home-assistant-main > ha-panel-custom > woow-blueprint-panel
  const result = await page.evaluate(() => {
    function findPanel() {
      // Try direct
      let panel = document.querySelector('woow-blueprint-panel');
      if (panel) return panel;

      // Try nested HA structure
      const ha = document.querySelector('home-assistant');
      if (!ha || !ha.shadowRoot) return null;

      const main = ha.shadowRoot.querySelector('home-assistant-main');
      if (!main || !main.shadowRoot) return null;

      // Try multiple paths
      const paths = [
        'ha-panel-custom',
        'partial-panel-resolver',
      ];

      for (const path of paths) {
        const el = main.shadowRoot.querySelector(path);
        if (el) {
          const sr = el.shadowRoot;
          if (sr) {
            panel = sr.querySelector('woow-blueprint-panel');
            if (panel) return panel;
          }
          // Try one more level
          panel = el.querySelector('woow-blueprint-panel');
          if (panel) return panel;
        }
      }
      return null;
    }

    const panel = findPanel();
    if (!panel) return { error: 'woow-blueprint-panel not found' };
    if (!panel.shadowRoot) return { error: 'panel has no shadowRoot' };

    const menuBtn = panel.shadowRoot.getElementById('menu-toggle');
    const header = panel.shadowRoot.querySelector('.header');
    const h1 = header ? header.querySelector('h1') : null;

    return {
      hasMenuBtn: !!menuBtn,
      menuBtnTag: menuBtn ? menuBtn.tagName : null,
      menuBtnClass: menuBtn ? menuBtn.className : null,
      headerChildren: header ? header.children.length : 0,
      firstChildTag: header && header.children[0] ? header.children[0].tagName : null,
      title: h1 ? h1.textContent : null,
      haIcon: menuBtn ? (menuBtn.querySelector('ha-icon') ? menuBtn.querySelector('ha-icon').getAttribute('icon') : 'no ha-icon') : null
    };
  });
  console.log('RESULT:', JSON.stringify(result, null, 2));

  // Take screenshot
  await page.screenshot({ path: '/tmp/hamburger-result.png', timeout: 10000 }).catch(e => {
    console.log('Screenshot failed:', e.message.substring(0, 80));
  });

  return result;
}
