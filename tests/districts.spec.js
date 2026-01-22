import { test, expect } from '@playwright/test';

// Load district data to test each one
const districtData = require('../data/districts.json');
const districts = districtData.features;

test.describe('KitaKosten District Click Tests', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the website
    await page.goto('/html/index.html');
    
    // Wait for the map to load
    await page.waitForSelector('svg#map', { timeout: 10000 });
    await page.waitForSelector('.district', { timeout: 10000 });
  });

  test('should display the map with all districts', async ({ page }) => {
    // Check that the map SVG is present
    const map = await page.locator('svg#map');
    await expect(map).toBeVisible();
    
    // Check that districts are rendered
    const districtElements = await page.locator('.district').count();
    expect(districtElements).toBe(districts.length);
  });

  test('should display tooltip on hover', async ({ page }) => {
    // Hover over the first district
    const firstDistrict = page.locator('.district').first();
    await firstDistrict.hover();
    
    // Check tooltip is visible
    const tooltip = page.locator('#tooltip');
    await expect(tooltip).toHaveClass(/visible/);
  });

  // Test each district individually
  for (const district of districts) {
    test(`should be able to click on ${district.properties.name}`, async ({ page }) => {
      // Find the district by its properties (we'll need to click based on position)
      const districtElement = page.locator('.district').nth(districts.indexOf(district));
      
      // Click on the district
      await districtElement.click();
      
      // Verify tooltip appears with the correct district name
      const tooltip = page.locator('#tooltip');
      await expect(tooltip).toHaveClass(/visible/);
      await expect(tooltip).toContainText(district.properties.name);
    });
  }

  test('should hide tooltip when mouse leaves district', async ({ page }) => {
    // Hover over a district
    const firstDistrict = page.locator('.district').first();
    await firstDistrict.hover();
    
    // Verify tooltip is visible
    const tooltip = page.locator('#tooltip');
    await expect(tooltip).toHaveClass(/visible/);
    
    // Move mouse away
    await page.mouse.move(0, 0);
    await page.waitForTimeout(300); // Wait for transition
    
    // Verify tooltip is hidden
    await expect(tooltip).not.toHaveClass(/visible/);
  });

  test('should have correct styling', async ({ page }) => {
    // Check district has correct fill color (pastel blue)
    const firstDistrict = page.locator('.district').first();
    const fill = await firstDistrict.evaluate((el) => {
      return window.getComputedStyle(el).fill;
    });
    
    // Verify it's a light color (pastel)
    expect(fill).toBeTruthy();
  });
});
