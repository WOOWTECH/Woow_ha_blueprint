async (page) => {
  // Use minimal wait condition
  const resp = await page.goto('http://localhost:15133/', { waitUntil: 'commit', timeout: 15000 });
  console.log('Status:', resp.status());
  // Wait for DOM to settle
  await page.waitForTimeout(8000);
  return page.url();
}
