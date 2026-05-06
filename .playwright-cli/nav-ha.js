async (page) => {
  page.setDefaultTimeout(0);
  page.setDefaultNavigationTimeout(0);

  // Fire and forget navigation
  page.goto('http://localhost:15133/', { waitUntil: 'domcontentloaded' }).catch(() => {});
  // Just wait
  await page.waitForTimeout(15000);

  return page.url();
}
