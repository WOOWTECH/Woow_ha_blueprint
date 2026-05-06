async (page) => {
  const result = await page.evaluate(async () => {
    try {
      const r = await fetch('http://localhost:15133/auth/providers');
      const data = await r.json();
      return JSON.stringify(data);
    } catch (e) {
      return 'error: ' + e.message;
    }
  });
  return result;
}
