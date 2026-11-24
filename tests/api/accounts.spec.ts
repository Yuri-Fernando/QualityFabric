import { test, expect } from '../support/fixtures';
import { syntheticAccount } from '../support/data';
import { expectStatus, expectJsonFields } from '../../packages/qa-core/src/assertions';

test('@smoke @regression creates customer, CRM and billing links', async ({ demoApi }) => {
  const customer = syntheticAccount();
  const response = await demoApi.createAccount(customer);
  await expectStatus(response, 201);
  const account = await expectJsonFields(response, ['id','invoice_id','crm_record_id','billing_record_id']);
  const [crm, billing, invoices] = await Promise.all([
    demoApi.get(`/mock/salesforce/accounts/${account.id}`),
    demoApi.get(`/mock/cbill/subscriptions/${account.id}`),
    demoApi.get(`/accounts/${account.id}/invoices`),
  ]);
  expect(crm.ok()).toBeTruthy(); expect(billing.ok()).toBeTruthy();
  expect((await crm.json())._mock).toBe(true);
  expect((await billing.json()).amount_cents).toBe(9900);
  expect((await invoices.json())).toHaveLength(1);
});

test('@regression replays idempotency without a second invoice', async ({ demoApi }) => {
  const customer = syntheticAccount();
  const key = `idem-${Date.now()}-${Math.random()}`;
  const first = await demoApi.createAccount(customer, key);
  const second = await demoApi.createAccount(customer, key);
  await expectStatus(first, 201); await expectStatus(second, 200);
  expect((await first.json()).invoice_id).toBe((await second.json()).invoice_id);
});

test('@regression rejects invalid email with 422', async ({ demoApi }) => {
  const response = await demoApi.createAccount({ full_name: 'QA Negative', email: 'invalid', plan: 'basic' });
  await expectStatus(response, 422);
});
