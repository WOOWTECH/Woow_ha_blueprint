async (page) => {
  const context = page.context();
  const p = await context.newPage();
  p.setDefaultTimeout(0);
  p.setDefaultNavigationTimeout(0);

  // Navigate with race against waitForTimeout
  const navDone = p.goto('http://localhost:15133/', { waitUntil: 'commit' })
    .then(r => true).catch(() => false);
  await p.waitForTimeout(20000);

  console.log('URL:', p.url());

  // If at auth, login
  if (p.url().includes('auth')) {
    await p.waitForTimeout(3000);
    const loginResult = await p.evaluate(async () => {
      await new Promise(r => window.setTimeout(r, 2000));
      const ha = document.querySelector('ha-authorize');
      if (!ha?.shadowRoot) return 'no ha-authorize';
      const flow = ha.shadowRoot.querySelector('ha-auth-flow');
      if (!flow?.shadowRoot) return 'no ha-auth-flow';
      const local = flow.shadowRoot.querySelector('ha-local-auth-flow');
      if (!local?.shadowRoot) return 'no ha-local-auth-flow';
      const sr = local.shadowRoot;
      const tf = sr.querySelector('ha-textfield');
      const pf = sr.querySelector('ha-password-field');
      if (!tf || !pf) return 'no fields';
      tf.value = 'admin';
      pf.value = 'admin';
      const ti = tf.shadowRoot?.querySelector('input');
      const pi = pf.shadowRoot?.querySelector('input');
      if (ti) { ti.value = 'admin'; ti.dispatchEvent(new Event('input', {bubbles:true,composed:true})); }
      if (pi) { pi.value = 'admin'; pi.dispatchEvent(new Event('input', {bubbles:true,composed:true})); }
      await new Promise(r => window.setTimeout(r, 500));
      const btn = sr.querySelector('ha-button, mwc-button, button');
      if (btn) { btn.click(); return 'submitted'; }
      return 'no btn: ' + [...sr.children].map(c=>c.tagName).join(',');
    }).catch(e => 'error: ' + e.message);
    console.log('Login:', loginResult);
    await p.waitForTimeout(10000);
    console.log('After login:', p.url());
  }

  // Go to panel
  p.goto('http://localhost:15133/woow-blueprints', { waitUntil: 'commit' }).catch(()=>{});
  await p.waitForTimeout(15000);
  console.log('Panel URL:', p.url());

  // Check hamburger
  const check = await p.evaluate(() => {
    const ha = document.querySelector('home-assistant');
    if (!ha?.shadowRoot) return {e:'no HA'};
    const main = ha.shadowRoot.querySelector('home-assistant-main');
    if (!main?.shadowRoot) return {e:'no main'};
    const custom = main.shadowRoot.querySelector('ha-panel-custom');
    if (!custom?.shadowRoot) return {e:'no panel-custom'};
    const panel = custom.shadowRoot.querySelector('woow-blueprint-panel');
    if (!panel?.shadowRoot) return {e:'no woow-panel'};
    const btn = panel.shadowRoot.getElementById('menu-toggle');
    const h1 = panel.shadowRoot.querySelector('h1');
    return { menuBtn:!!btn, icon: btn?.querySelector('ha-icon')?.getAttribute('icon'), title: h1?.textContent, kids: panel.shadowRoot.querySelector('.header')?.children.length };
  }).catch(e=>({e:e.message}));
  console.log('RESULT:', JSON.stringify(check));

  await p.screenshot({ path: '/tmp/hamburger-final.png' }).catch(()=>console.log('screenshot skip'));
  await p.close();
  return check;
}
