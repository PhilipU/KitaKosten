const { test, expect } = require('@playwright/test');

test('Debug: Check console output from map.js', async ({ page }) => {
  // Listen to console messages from the page
  const consoleMessages = [];
  page.on('console', msg => {
    const text = msg.text();
    consoleMessages.push(text);
    console.log(`[BROWSER] ${text}`);
  });
  
  await page.goto('http://localhost:8000/html/index.html');
  
  // Wait for map to load
  await page.waitForSelector('.district', { timeout: 10000 });
  
  // Wait a bit for all console logs to come through
  await page.waitForTimeout(500);
  
  console.log('\n=== Console output captured ===');
  console.log(`Total messages: ${consoleMessages.length}`);
});
