import { test, expect } from '../support/fixtures';
import { syntheticAccount } from '../support/data';

test('@smoke @regression activates a customer and displays confirmation', async ({ accountPage, page }) => {
  const customer = syntheticAccount('pro');
  await accountPage.open();
  await accountPage.register(customer.full_name, customer.email, customer.plan);
  await expect(accountPage.success()).toContainText('Cliente ativado. Fatura: R$ 99,00');
  await expect(accountPage.accountList()).toContainText(customer.email);
  await expect(page.getByLabel('E-mail')).toHaveValue('');
});

test('@regression gives feedback when an email is already used', async ({ accountPage, demoApi }) => {
  const customer = syntheticAccount('basic');
  const seeded = await demoApi.createAccount(customer);
  expect(seeded.status()).toBe(201);
  await accountPage.open();
  await accountPage.register(customer.full_name, customer.email, customer.plan);
  await expect(accountPage.success()).toContainText('Account email already exists');
});
