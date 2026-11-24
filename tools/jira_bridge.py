"""Safe Jira Cloud REST v3 adapter. Dry-run only unless --send --confirm are passed.

No fake Jira credentials, tickets, or connectivity claims are made.
"""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


def build_issue(defect: dict, project_key: str) -> dict:
    required = ('title', 'steps', 'expected', 'actual', 'severity')
    missing = [key for key in required if not defect.get(key)]
    if missing:
        raise ValueError(f'Missing defect fields: {missing}')
    paragraphs = [
        f"Severity (team-defined, not native Jira priority): {defect['severity']}",
        'Steps to reproduce:', *[f'{index}. {step}' for index, step in enumerate(defect['steps'], 1)],
        f"Expected: {defect['expected']}", f"Actual: {defect['actual']}",
        f"Evidence: {defect.get('evidence', 'Not attached')}"
    ]
    adf = {"type": "doc", "version": 1,
           "content": [{"type": "paragraph", "content": [{"type": "text", "text": p}]} for p in paragraphs]}
    return {"fields": {"project": {"key": project_key}, "issuetype": {"name": "Bug"},
                       "summary": defect["title"], "description": adf,
                       "labels": ["qualityfabric", "qa-evidence"]}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('defect', type=Path)
    parser.add_argument('--send', action='store_true', help='Allow request to Jira (requires --confirm)')
    parser.add_argument('--confirm', action='store_true', help='Second explicit write confirmation')
    args = parser.parse_args()
    issue = build_issue(json.loads(args.defect.read_text(encoding='utf-8')),
                        os.getenv('JIRA_PROJECT_KEY', 'DEMO'))
    if not (args.send and args.confirm):
        print('DRY RUN: No request made to Jira. Payload preview:')
        print(json.dumps(issue, ensure_ascii=False, indent=2))
        return
    base = os.getenv('JIRA_BASE_URL', '').strip().rstrip('/')
    email, token = os.getenv('JIRA_EMAIL', ''), os.getenv('JIRA_API_TOKEN', '')
    if not base.startswith('https://') or not email or not token or not os.getenv('JIRA_PROJECT_KEY'):
        sys.exit('Missing JIRA_BASE_URL (HTTPS), JIRA_EMAIL, JIRA_API_TOKEN or JIRA_PROJECT_KEY')
    authorization = base64.b64encode(f'{email}:{token}'.encode()).decode()
    req = urllib.request.Request(base + '/rest/api/3/issue',
        data=json.dumps(issue).encode(), method='POST', headers={
            'Authorization': f'Basic {authorization}', 'Accept': 'application/json',
            'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            print('Jira response:', response.status, response.read().decode())
    except urllib.error.HTTPError as error:
        print('Jira rejected request:', error.code, error.read().decode(), file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
