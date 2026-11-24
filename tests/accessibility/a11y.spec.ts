import AxeBuilder from '@axe-core/playwright';
import { test, expect } from '../support/fixtures';

test('@regression basic automated WCAG A/AA scan', async ({ page }) => {
  await page.goto('/');
  const result = await new AxeBuilder({ page })
    .withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa'])
    .analyze();
  expect(result.violations).toEqual([]);
});
