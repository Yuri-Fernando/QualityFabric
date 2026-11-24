import { test, expect } from '../support/fixtures';
import { syntheticAccount } from '../support/data';

// All faults are supported ONLY by the local training SUT (TEST_MODE=1).
for (const provider of ['crm_unavailable', 'billing_unavailable'] as const) {
  test(`@regression @resilience ${provider} rejects activation without partial persistence`, async ({ demoApi }) => {
    const customer = syntheticAccount('basic');
    const response = await demoApi.post('/accounts', customer, {'X-Demo-Fault':provider});
    expect(response.status()).toBe(503);
    const accounts = await demoApi.get('/accounts');
    const list: Array<{email:string}> = await accounts.json();
    // Each test uses unique data even when workers run in parallel.
    // Other tests are permitted to concurrently create accounts; do not assert total count.
    expect(list.some(item => item.email === customer.email)).toBe(false);
  });
}
