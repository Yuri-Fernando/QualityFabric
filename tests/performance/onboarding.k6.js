// Optional k6 performance smoke test: run only on the provided LOCAL SUT.
import http from 'k6/http';
import { check, sleep } from 'k6';
export const options = { vus: 3, duration: '12s', thresholds: { http_req_failed: ['rate<0.02'], http_req_duration: ['p(95)<800'] } };
const base = __ENV.BASE_URL || 'http://127.0.0.1:8000';
export default function () {
  const email = `k6-${__VU}-${__ITER}-${Date.now()}@example.test`;
  const res = http.post(`${base}/api/v1/accounts`, JSON.stringify({ full_name:'Load Tester',email,plan:'basic' }),
    { headers: { 'X-API-Key': __ENV.DEMO_API_KEY || 'demo-local-key', 'Content-Type':'application/json' } });
  check(res, { 'created': r => r.status === 201, 'invoice returned': r => Boolean(r.json('invoice_id')) });
  sleep(0.5);
}

// k6 summary is a real machine-readable artifact; the Quality Hub ingests it.
// Optional: K6_WEB_DASHBOARD=true K6_WEB_DASHBOARD_EXPORT=reports/k6-web.html k6 run ...
export function handleSummary(data) {
  return { 'reports/k6-summary.json': JSON.stringify(data, null, 2), stdout: 'QualityFabric k6 summary saved in reports/k6-summary.json\n' };
}
