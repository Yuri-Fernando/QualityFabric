"""Run the lab, import fresh evidence and generate the offline dashboard."""
import argparse
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from qualityfabric.analytics import DEFAULT_DB, ingest
from tools.export_dashboard import make_snapshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-id')
    parser.add_argument('--branch', default=os.environ.get('GITHUB_REF_NAME', 'local'))
    parser.add_argument('--environment', default='local')
    parser.add_argument('--db', type=Path, default=DEFAULT_DB)
    args = parser.parse_args()

    identifier = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid4().hex[:8]
    evidence = Path('reports/runs') / identifier
    evidence.mkdir(parents=True)
    junit = evidence / 'junit-python.xml'
    coverage = evidence / 'coverage.xml'
    test_environment = {
        **os.environ,
        'DATABASE_URL': 'sqlite://',
        'DEMO_API_KEY': 'demo-local-key',
        'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1',
        'COVERAGE_FILE': str(evidence / '.coverage'),
    }
    pytest = subprocess.run(
        [sys.executable, '-m', 'pytest', '-p', 'pytest_cov.plugin', '-p', 'no:cacheprovider',
         f'--junitxml={junit}', '--cov=apps.demo_crm', f'--cov-report=xml:{coverage}'],
        env=test_environment,
        check=False,
    )
    if pytest.returncode not in (0, 1) or not junit.is_file() or not coverage.is_file():
        print(f'Test execution stopped before complete evidence was produced: {evidence}', file=sys.stderr)
        return pytest.returncode or 1

    result = ingest(
        project='TelecomFlow', build_id=args.build_id or identifier,
        branch=args.branch, environment=args.environment, db_path=args.db,
        junit=[junit], coverage=coverage, min_tests=70, min_coverage=90,
    )
    dashboard = make_snapshot(db=args.db)
    print(f"Quality gate {result['gate_status']}: {result['passed']}/{result['tests']} passed, "
          f"{result['coverage_pct']}% line coverage")
    for reason in result['gate_reasons']:
        print(reason)
    print(f'Evidence: {evidence} | dashboard: {dashboard}', flush=True)

    smoke = subprocess.run(
        [sys.executable, '-m', 'scripts.smoke_http', '--out', str(evidence / 'http-smoke.json')],
        check=False,
    )
    return int(pytest.returncode != 0 or smoke.returncode != 0 or result['gate_status'] != 'passed')


if __name__ == '__main__':
    sys.exit(main())
