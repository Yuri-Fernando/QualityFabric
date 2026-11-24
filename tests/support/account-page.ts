import type { Page } from '@playwright/test';

/** Page Object locators follow accessible roles, not brittle CSS chains. */
export class AccountPage {
  constructor(private readonly page: Page) {}

  async open() { await this.page.goto('/'); }

  async register(fullName: string, email: string, plan: 'basic'|'pro'|'enterprise') {
    await this.page.getByLabel('Nome completo').fill(fullName);
    await this.page.getByLabel('E-mail').fill(email);
    await this.page.getByLabel('Plano').selectOption(plan);
    await this.page.getByRole('button', { name: 'Criar cliente e ativar' }).click();
  }

  success() { return this.page.getByRole('status'); }
  accountList() { return this.page.locator('#account-list'); }
  accountCount() { return this.page.locator('#metric-accounts'); }
}
