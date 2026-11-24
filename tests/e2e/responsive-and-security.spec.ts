import { test, expect } from '../support/fixtures';
import { syntheticAccount } from '../support/data';

test('@regression responsive activation on mobile viewport', async ({ page, accountPage }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await accountPage.open();
  await expect(page.getByRole('heading', { name: /Ativação de assinatura/ })).toBeVisible();
  const customer = syntheticAccount('basic');
  await accountPage.register(customer.full_name, customer.email, customer.plan);
  await expect(accountPage.success()).toContainText('Cliente ativado');
  await expect(accountPage.accountList()).toContainText(customer.email);
});

test('@security frontend renders untrusted customer names as plain text', async ({ page, accountPage }) => {
  const customer = syntheticAccount('basic');
  const suspiciousName = '<img src=x onerror=alert(1)>';
  await accountPage.open();
  await accountPage.register(suspiciousName, customer.email, customer.plan);
  await expect(accountPage.accountList()).toContainText(suspiciousName);
  await expect(accountPage.accountList().locator('img')).toHaveCount(0);
});
