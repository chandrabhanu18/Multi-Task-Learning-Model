import { test, expect } from '@playwright/test';

test('streamlit main page has required testids', async ({ page }) => {
  await page.goto('/');
  const grad = page.locator('[data-testid="gradient-conflict-monitor"]');
  const perf = page.locator('[data-testid="performance-dashboard"]');
  const repr = page.locator('[data-testid="representation-inspector"]');

  await expect(grad).toHaveCount(1);
  await expect(perf).toHaveCount(1);
  await expect(repr).toHaveCount(1);
});
