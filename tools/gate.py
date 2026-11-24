"""Quality gate on JUnit XML output, used after test execution.

Does not fabricate coverage: only checks real result files supplied by runners.
"""
import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def inspect(path: Path):
    root = ET.parse(path).getroot()
    nodes = [root] if root.tag == 'testsuite' else list(root.findall('testsuite'))
    results = dict(tests=0, failures=0, errors=0, skipped=0)
    for n in nodes:
        for field in results:
            results[field] += int(n.get(field, 0))
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('reports', nargs='+', type=Path)
    parser.add_argument('--min-tests', type=int, default=1)
    args = parser.parse_args()
    totals = dict(tests=0, failures=0, errors=0, skipped=0)
    for path in args.reports:
        if not path.exists():
            sys.exit(f'FAIL missing required evidence: {path}')
        report = inspect(path)
        print(f'{path}: {report}')
        for k in totals:
            totals[k] += report[k]
    passed = (totals['tests'] - totals['skipped'] >= args.min_tests and
              totals['failures'] == 0 and totals['errors'] == 0)
    print(f"{'PASS' if passed else 'FAIL'} quality gate: {totals}")
    sys.exit(0 if passed else 1)


if __name__ == '__main__':
    main()
