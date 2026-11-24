import { test as coreTest, expect } from '../../packages/qa-core/src/fixtures';
import { AccountPage } from './account-page';
import { TelecomFlowApi } from './telecomflow-api';

type TelecomFlowFixtures = { accountPage: AccountPage; demoApi: TelecomFlowApi };
export const test = coreTest.extend<TelecomFlowFixtures>({
  accountPage: async ({ page }, use) => { await use(new AccountPage(page)); },
  demoApi: async ({ request }, use) => { await use(new TelecomFlowApi(request, '/api/v1')); },
});
export { expect };
