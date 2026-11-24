import json
from pathlib import Path
from tools.ai_test_designer import sanitize, offline_suggestions
from tools.jira_bridge import build_issue
from tools.gate import inspect


def test_ai_redacts_email_token_and_preserves_human_review():
    raw = 'email alice@example.com, Authorization: Bearer abc.xyz; API_KEY=secret123'
    redacted = sanitize(raw)
    assert 'alice@example.com' not in redacted
    assert 'abc.xyz' not in redacted
    assert 'secret123' not in redacted
    suggestion = offline_suggestions(raw)
    assert suggestion['human_review_required'] is True
    assert suggestion['mode'] == 'offline_heuristic'


def test_jira_adapter_generates_valid_atlassian_document_format():
    doc = Path(__file__).resolve().parents[2] / 'docs/defects/BUG-001-example.json'
    issue = build_issue(json.loads(doc.read_text()), 'DEMO')
    assert issue['fields']['issuetype']['name'] == 'Bug'
    assert issue['fields']['description']['type'] == 'doc'
    assert issue['fields']['project']['key'] == 'DEMO'


def test_quality_gate_parses_real_junit_structure(tmp_path):
    report = tmp_path / 'test.xml'
    report.write_text('<testsuites><testsuite name="unit" tests="3" failures="1" errors="0" skipped="1"/></testsuites>')
    assert inspect(report) == {'tests': 3, 'failures': 1, 'errors': 0, 'skipped': 1}
