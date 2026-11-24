import { test as base, expect } from '@playwright/test';
import { ApiClient } from './api-client';

/** Core fixture is domain-agnostic. Extend it in each consumer project. */
type CoreFixtures = { qaApi: ApiClient };
export const test = base.extend<CoreFixtures>({
  qaApi: async ({ request }, use) => {
    await use(new ApiClient(request, process.env.QA_API_PREFIX ?? ''));
  },
});
export { expect };
