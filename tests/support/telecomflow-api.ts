import { ApiClient } from '../../packages/qa-core/src/api-client';

/** TelecomFlow-specific endpoint helpers, isolated from QA core. */
export class TelecomFlowApi extends ApiClient {
  createAccount(data: {full_name:string;email:string;plan:'basic'|'pro'|'enterprise'}, key?:string) {
    return this.post('/accounts', data, key ? {'Idempotency-Key':key} : {});
  }
}
