"""QualityFabric CLI - import test results from any repository into the QA analytics dashboard.
Usage: python -m qualityfabric.cli ingest --project app --build-id local-001 --junit reports/junit.xml
"""
import argparse
import json
import os
import sys
from xml.etree.ElementTree import ParseError
from pathlib import Path
from .analytics import DEFAULT_DB, export_runs_csv, ingest, overview


def make_parser():
    parser = argparse.ArgumentParser(prog='qualityfabric', description='Reusable evidence-backed QA command line')
    sub = parser.add_subparsers(dest='command', required=True)
    load = sub.add_parser('ingest', help='Import real JUnit/Playwright, coverage and k6 evidence')
    load.add_argument('--project', required=True)
    load.add_argument('--build-id', required=True)
    load.add_argument('--run-id')
    load.add_argument('--branch', default=os.getenv('GITHUB_REF_NAME', 'local'))
    load.add_argument('--environment', default='local')
    load.add_argument('--junit', type=Path, action='append', default=[])
    load.add_argument('--playwright', type=Path, action='append', default=[])
    load.add_argument('--coverage', type=Path)
    load.add_argument('--k6', type=Path)
    load.add_argument('--defects', type=Path)
    load.add_argument('--db', type=Path, default=DEFAULT_DB)
    load.add_argument('--min-tests', type=int, default=1)
    load.add_argument('--min-coverage', type=float)
    load.add_argument('--max-p95-ms', type=float)
    load.add_argument('--fail-on-gate', action='store_true', help='Block CI if gate is blocked')
    load.add_argument('--synthetic', action='store_true', help='Explicitly mark synthetic fixtures (hidden from dashboard)')
    ls = sub.add_parser('summary', help='Show project metrics based on persisted evidence')
    ls.add_argument('--project')
    ls.add_argument('--db', type=Path, default=DEFAULT_DB)
    exp = sub.add_parser('export', help='Write run audit trail to CSV (real data only)')
    exp.add_argument('--project')
    exp.add_argument('--db', type=Path, default=DEFAULT_DB)
    exp.add_argument('--out', type=Path, required=True)
    return parser


def main(argv=None):
    args = make_parser().parse_args(argv)
    try:
        if args.command == 'ingest':
            result = ingest(project=args.project, build_id=args.build_id, run_id=args.run_id,
                            branch=args.branch, environment=args.environment,
                            junit=args.junit, playwright=args.playwright, coverage=args.coverage,
                            k6=args.k6, defects=args.defects, db_path=args.db,
                            origin='synthetic' if args.synthetic else 'real',
                            min_tests=args.min_tests, min_coverage=args.min_coverage,
                            max_p95_ms=args.max_p95_ms)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 1 if args.fail_on_gate and result['gate_status'] != 'passed' else 0
        if args.command == 'summary':
            print(json.dumps(overview(db_path=args.db, project=args.project), ensure_ascii=False, indent=2))
            return 0
        if args.command == 'export':
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(export_runs_csv(db_path=args.db, project=args.project), encoding='utf-8')
            print(f'Saved {args.out}')
            return 0
    except (OSError, ValueError, ParseError) as exc:
        print(f'QUALITYFABRIC ERROR: {exc}', file=sys.stderr)
        return 2
    return 2


if __name__ == '__main__':
    sys.exit(main())
