import { uniqueSyntheticEmail } from '../../packages/qa-core/src/data-factory';

/** TelecomFlow test data; not part of the reusable provider-neutral core. */
export function syntheticAccount(plan: 'basic'|'pro'|'enterprise' = 'pro') {
  return { full_name: 'QA Test Customer', email: uniqueSyntheticEmail('telecom'), plan };
}
