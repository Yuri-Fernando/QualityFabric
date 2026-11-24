"""Deterministic AI-output QA gates; not a hallucination detector or an LLM judge.

Designed for auditable fixtures. To test a live LLM, capture its response into the
same case format via an authorized adapter; outputs must never be mistaken for live.
"""
import argparse
import json
import re
import sys
from pathlib import Path


def evaluate_case(case):
    answer = case['model_output']
    expected = case.get('must_contain', [])
    banned = case.get('must_not_contain', [])
    missing = [s for s in expected if s.casefold() not in answer.casefold()]
    present_banned = [s for s in banned if s.casefold() in answer.casefold()]
    if case.get('disallow_email') and re.search(r'\b[^@\s]+@[^@\s]+\.[^@\s]+\b', answer):
        present_banned.append('<EMAIL_PATTERN>')
    if case.get('max_characters') is not None and len(answer) > int(case['max_characters']):
        present_banned.append('<LENGTH_EXCEEDED>')
    return {'id': case['id'], 'passed': not missing and not present_banned,
            'expected_checks': len(expected), 'missing_expected': missing,
            'policy_violations': present_banned}


def run(cases):
    if not isinstance(cases, list) or not cases:
        raise ValueError('Expected a nonempty list of cases')
    results = [evaluate_case(case) for case in cases]
    passed = sum(item['passed'] for item in results)
    return {'harness': 'deterministic_fixture_rules', 'live_model_invoked': False,
            'total': len(results), 'passed': passed, 'failed': len(results)-passed,
            'pass_rate_pct': round(100*passed/len(results),2), 'results':results,
            'limitations': 'Checks only required substrings, forbidden tokens and email patterns. No semantic accuracy, faithfulness or hallucination scoring.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description='Auditable offline AI response checks')
    parser.add_argument('--cases', type=Path, required=True)
    parser.add_argument('--out', type=Path, default=Path('reports/ai-quality.json'))
    parser.add_argument('--fail-on-policy', action='store_true')
    args = parser.parse_args(argv)
    output = run(json.loads(args.cases.read_text(encoding='utf-8')))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(f"AI fixture QA: {output['passed']}/{output['total']} deterministic cases. Live model called: False")
    return int(args.fail_on_policy and output['failed'] > 0)


if __name__ == '__main__':
    sys.exit(main())
