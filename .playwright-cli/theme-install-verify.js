async (page) => {
  const result = await page.evaluate(async () => {
    try {
      var base = 'http://localhost:15133';
      var cid = base + '/';

      // Login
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
      var tokenData = await r3.json();
      var token = tokenData.access_token;

      // Get config with themes
      var r4 = await fetch(base + '/api/config', {
        headers: { 'Authorization': 'Bearer ' + token }
      });
      var config = await r4.json();

      var themeNames = Object.keys(config.themes || {});

      // Classify themes by family
      var families = {};
      themeNames.forEach(function(name) {
        var family = 'Other';
        var n = name.toLowerCase();
        if (n.indexOf('woow') !== -1) family = 'Woow';
        else if (n.indexOf('ios') !== -1) family = 'iOS';
        else if (n.indexOf('frosted') !== -1 || n.indexOf('glass') !== -1) family = 'Frosted Glass';
        else if (n.indexOf('vision') !== -1 || n.indexOf('liquid') !== -1) family = 'VisionOS/Liquid Glass';
        else if (n.indexOf('metro') !== -1 || n.indexOf('fluent') !== -1) family = 'Metro/Fluent';
        else if (n.indexOf('google') !== -1 || n.indexOf('material') !== -1) family = 'Google';
        else if (n.indexOf('apporo') !== -1) family = 'Apporo';

        if (!families[family]) families[family] = [];
        families[family].push(name);
      });

      return JSON.stringify({
        success: true,
        ha_version: config.version,
        total_themes: themeNames.length,
        theme_names: themeNames.sort(),
        families: families,
        family_counts: Object.keys(families).reduce(function(acc, k) { acc[k] = families[k].length; return acc; }, {})
      });
    } catch (e) {
      return JSON.stringify({ error: e.message });
    }
  });
  return result;
}
