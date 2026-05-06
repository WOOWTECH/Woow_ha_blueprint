async (page) => {
  // Disable timeout for navigation since HA is heavy
  page.setDefaultTimeout(120000);
  page.setDefaultNavigationTimeout(120000);

  // Try navigating with no wait condition
  await page.evaluate(() => {
    window.location.href = 'http://localhost:15133/';
  }).catch(() => {});

  // Just wait for network to settle
  await page.waitForTimeout(10000);

  const url = page.url();
  console.log('URL:', url);
  return url;
}
