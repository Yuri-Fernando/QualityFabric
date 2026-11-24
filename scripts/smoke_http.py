"""Run a real local HTTP smoke without touching the persistent demo DB."""
import argparse
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fetch(url, data=None, headers=None):
    payload = None if data is None else json.dumps(data).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=payload, method='POST' if data else 'GET',
            headers=headers or {}), timeout=4) as response:
        body = response.read().decode()
        return response.status, body, response.headers.get('content-type', '')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'reports/http-smoke.json')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='qualityfabric-smoke-') as tmp:
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0))
            port = s.getsockname()[1]
        env = os.environ.copy()
        env['DATABASE_URL'] = 'sqlite:///' + str(Path(tmp) / 'smoke.db')
        env['DEMO_API_KEY'] = 'demo-local-key'
        env['TEST_MODE'] = '1'
        process = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'apps.demo_crm.main:app',
                '--host', '127.0.0.1', '--port', str(port), '--log-level', 'error'],
                cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        base = f'http://127.0.0.1:{port}'
        try:
            for _ in range(80):
                try:
                    code, body, _ = fetch(base + '/api/v1/health')
                    assert code == 200 and json.loads(body)['status'] == 'ok'
                    break
                except (urllib.error.URLError, ConnectionError):
                    if process.poll() is not None:
                        raise RuntimeError(process.stderr.read().decode(errors='replace'))
                    time.sleep(0.1)
            else:
                raise RuntimeError('Server did not start')
            code, html, _ = fetch(base + '/')
            assert code == 200 and 'TelecomFlow' in html
            headers = {'X-API-Key': 'demo-local-key', 'Content-Type': 'application/json'}
            create_headers = {**headers, 'Idempotency-Key': 'smoke-onboarding'}
            payload = {'full_name': 'Smoke Tester', 'email': 'smoke@example.test', 'plan': 'pro'}
            with ThreadPoolExecutor(max_workers=2) as pool:
                attempts = [pool.submit(fetch, base + '/api/v1/accounts', payload, create_headers)
                            for _ in range(2)]
                responses = sorted((attempt.result() for attempt in attempts), key=lambda response: response[0])
            assert [response[0] for response in responses] == [200, 201]
            data = json.loads(responses[1][1])
            assert json.loads(responses[0][1]) == data
            assert data['amount_cents'] == 9900
            code, text, _ = fetch(base + f"/api/v1/mock/cbill/subscriptions/{data['id']}", headers=headers)
            assert code == 200 and json.loads(text)['amount_cents'] == 9900
            code, text, _ = fetch(base + f"/api/v1/mock/salesforce/accounts/{data['id']}", headers=headers)
            assert code == 200 and json.loads(text)['_mock'] is True
            code, text, _ = fetch(base + '/api/v1/metrics', headers=headers)
            assert code == 200 and json.loads(text)['invoices'] == 1
            evidence = {'timestamp_utc': datetime.now(timezone.utc).isoformat(),
                 'mode': 'local_http', 'results': ['GET UI 200', 'GET health 200',
                 'POST account 201', 'Concurrent replay 200', 'GET billing mock 200', 'GET CRM mock 200',
                 'GET metrics 200'], 'synthetic_data_only': True}
            path = args.out
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(evidence, indent=2), encoding='utf-8')
            print('PASS HTTP live smoke: 7 checks; report:', path)
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == '__main__':
    main()
