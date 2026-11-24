"""Unit/integration tests for the portable reporting engine and actual local API."""
import json
import os
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from qualityfabric.analytics import (create_db, export_runs_csv, ingest, overview,
                                       parse_coverage, parse_defects, parse_junit,
                                       parse_k6, parse_playwright_json)
from qualityfabric.cli import main as cli_main
from apps.quality_hub.main import app


def write_junit(path, names=('successful', 'failed', 'skipped'), statuses=('passed', 'failed', 'skipped')):
    entries = []
    for name, status in zip(names, statuses):
        child = '' if status == 'passed' else f'<{ "failure" if status == "failed" else status } message="failure detail"/>'
        entries.append(f'<testcase classname="test_account" name="{name}" time="0.125">{child}</testcase>')
    path.write_text('<testsuites><testsuite name="qa">' + ''.join(entries) + '</testsuite></testsuites>')
    return path


def write_coverage(path, covered=83, valid=100):
    path.write_text(f'<coverage line-rate="{covered/valid}" lines-covered="{covered}" lines-valid="{valid}"/>')
    return path


def test_junit_statuses_and_duration(tmp_path):
    cases = parse_junit(write_junit(tmp_path / 'junit.xml'))
    assert [c['status'] for c in cases] == ['passed', 'failed', 'skipped']
    assert all(c['seconds'] == 0.125 for c in cases)
    assert 'failure detail' in cases[1]['message']


def test_junit_errors_distinguished_from_failures(tmp_path):
    f = tmp_path / 'r.xml'
    f.write_text('<testsuite><testcase name="broken"><error message="fatal"/></testcase></testsuite>')
    assert parse_junit(f)[0]['status'] == 'error'


def test_reject_bad_junit_document(tmp_path):
    f = tmp_path / 'b.xml'; f.write_text('<report />')
    with pytest.raises(ValueError, match='JUnit'):
        parse_junit(f)


def test_reject_too_large_evidence(tmp_path):
    f = tmp_path / 'b.xml'; f.write_bytes(b'a' * (25 * 1024 * 1024 + 1))
    with pytest.raises(ValueError, match='25 MiB'):
        parse_junit(f)


def test_coverage_parsing_counts_and_rate(tmp_path):
    p = write_coverage(tmp_path/'coverage.xml')
    assert parse_coverage(p) == 83.0
    p.write_text('<coverage line-rate="0.955"/>')
    assert parse_coverage(p) == 95.5


def test_k6_threshold_and_latency(tmp_path):
    f = tmp_path/'summary.json'
    f.write_text(json.dumps({'metrics': {
        'http_req_duration': {'values': {'p(95)': 184.6}, 'thresholds': {'p(95)<300': {'ok': True}}},
        'http_req_failed': {'values': {'rate': 0.016}},
    }}))
    result = parse_k6(f)
    assert result['performance_pass'] is True and result['p95_ms'] == 184.6
    assert result['http_error_rate_pct'] == 1.6
    data = json.loads(f.read_text())
    data['metrics']['http_req_duration']['thresholds']['p(95)<300']['ok'] = False
    f.write_text(json.dumps(data))
    assert parse_k6(f)['performance_breaches'] == ['http_req_duration: p(95)<300']


def test_playwright_json_detects_retry_flakiness(tmp_path):
    p = tmp_path/'pw.json'
    p.write_text(json.dumps({'suites': [{'title': 'api.spec.ts', 'specs': [{
        'title': 'responds', 'tests': [{'projectName': 'chromium', 'expectedStatus': 'passed',
            'results': [{'status': 'failed', 'duration': 750}, {'status': 'passed', 'duration': 350}]}]}]}]}))
    cases = parse_playwright_json(p)
    assert len(cases) == 1 and cases[0]['flaky'] is True
    assert cases[0]['seconds'] == 1.1 and cases[0]['status'] == 'passed'


def test_optional_defects(tmp_path):
    f = tmp_path / 'defects.json'
    f.write_text('[{"id":"BUG-11","title":"Invoice mismatch","severity":"critical","status":"open"}]')
    assert parse_defects(f)[0]['severity'] == 'critical'


def test_empty_dashboard_is_explicit(tmp_path):
    result = overview(db_path=tmp_path/'new.db')
    assert result['current'] is None and result['projects'] == []


def test_ingest_requires_actual_test_cases(tmp_path):
    f = tmp_path/'empty.xml'; f.write_text('<testsuite tests="0" />')
    with pytest.raises(ValueError, match='zero test cases'):
        ingest(project='app', build_id='build', junit=[f], db_path=tmp_path/'qa.db')


def test_ingest_failure_gate_and_filters(tmp_path):
    db = tmp_path/'qa.db'
    f = write_junit(tmp_path/'junit.xml')
    cov = write_coverage(tmp_path/'coverage.xml')
    result = ingest(project='billing', build_id='b-1', junit=[f], coverage=cov,
                    min_coverage=90.0, db_path=db)
    assert result['tests'] == 3 and result['failed'] == 1
    assert result['gate_status'] == 'blocked'
    assert 'Coverage below 90.0%' in result['gate_reasons']
    view = overview(db_path=db, project='billing')
    assert view['current']['coverage_pct'] == 83.0
    assert view['recent_failures'][0]['name'] == 'failed'
    assert overview(db_path=db, project='other')['current'] is None


def test_idempotent_reimport_same_run_id(tmp_path):
    f = write_junit(tmp_path/'junit.xml', ('ok',), ('passed',))
    db = tmp_path / 'qa.db'
    for _ in range(2):
        ingest(project='riskcredit', build_id='c4', run_id='fixed-id', junit=[f], db_path=db)
    con = create_db(db)
    try:
        assert con.execute('SELECT COUNT(*) FROM runs').fetchone()[0] == 1
        assert con.execute('SELECT COUNT(*) FROM cases').fetchone()[0] == 1
    finally:
        con.close()


def test_project_segmentation_and_historical_inconsistency(tmp_path):
    db = tmp_path/'qa.db'
    p = tmp_path/'j.xml'
    write_junit(p, ('repeat',), ('passed',))
    ingest(project='app1', build_id='build1', junit=[p], db_path=db)
    write_junit(p, ('repeat',), ('failed',))
    ingest(project='app1', build_id='build2', junit=[p], db_path=db)
    write_junit(p, ('repeat', 'isolated'), ('passed', 'failed'))
    ingest(project='app2', build_id='build3', junit=[p], db_path=db)
    view = overview(db_path=db, project='app1')
    assert len(view['runs']) == 2 and view['inconsistent_test_candidates'] == 1
    assert set(view['projects']) == {'app1','app2'}
    assert len(overview(db_path=db, project='app2')['runs']) == 1
    write_junit(p, ('isolated',), ('passed',))
    ingest(project='app1', build_id='build4', junit=[p], db_path=db)
    assert overview(db_path=db)['inconsistent_test_candidates'] == 1


def test_synthetic_evidence_hidden_by_default(tmp_path):
    f = write_junit(tmp_path/'s.xml', ('ok',), ('passed',))
    db = tmp_path/'qa.db'
    ingest(project='demo', build_id='fake', junit=[f], db_path=db, origin='synthetic')
    assert overview(db_path=db)['current'] is None
    assert overview(db_path=db, include_synthetic=True)['current']['origin'] == 'synthetic'


def test_no_coverage_is_null_not_zero(tmp_path):
    f = write_junit(tmp_path/'s.xml', ('ok',), ('passed',))
    r = ingest(project='demo', build_id='b', junit=[f], db_path=tmp_path/'db')
    assert r['coverage_pct'] is None and r['p95_ms'] is None


def test_missing_required_coverage_blocks(tmp_path):
    f = write_junit(tmp_path/'s.xml', ('ok',), ('passed',))
    r = ingest(project='demo', build_id='b', junit=[f], db_path=tmp_path/'db', min_coverage=80)
    assert r['gate_status'] == 'blocked' and 'Coverage evidence missing' in r['gate_reasons']


def test_export_csv_only_evidence(tmp_path):
    f = write_junit(tmp_path/'s.xml', ('ok',), ('passed',))
    db = tmp_path/'db'
    ingest(project='demo', build_id='b', junit=[f], db_path=db)
    output = export_runs_csv(db_path=db)
    assert 'demo' in output and 'coverage_pct' in output
    ingest(project='other', build_id='separate', junit=[f], db_path=db)
    output = export_runs_csv(db_path=db, project='demo')
    assert 'demo' in output and 'separate' not in output


def test_quality_hub_http_api_with_real_run(tmp_path, monkeypatch):
    db = tmp_path/'analytics.db'
    f = write_junit(tmp_path/'s.xml', ('ok',), ('passed',))
    record = ingest(project='telecom', build_id='release5', junit=[f], db_path=db)
    monkeypatch.setenv('QUALITY_HUB_DB', str(db))
    with TestClient(app) as client:
        home = client.get('/')
        assert home.status_code == 200 and 'Quality Command' in home.text
        assert client.get('/hub.js').status_code == 200
        overview_resp = client.get('/api/analytics/overview').json()
        assert overview_resp['current']['project'] == 'telecom'
        assert len(client.get(f"/api/analytics/runs/{record['id']}").json()['cases']) == 1
        assert client.get('/api/analytics/runs/missing').status_code == 404
        assert 'qualityfabric_tests_total' in client.get('/metrics').text
        assert 'release5' in client.get('/api/analytics/export.csv').text


def test_cli_ingest_and_summary(tmp_path, capsys):
    f = write_junit(tmp_path/'s.xml', ('ok',), ('passed',))
    db = tmp_path/'qa.db'
    assert cli_main(['ingest','--project','jarvis','--build-id','build0','--junit',str(f),'--db',str(db)]) == 0
    assert cli_main(['summary','--project','jarvis','--db',str(db)]) == 0
    assert 'jarvis' in capsys.readouterr().out


def test_cli_gate_fails_only_when_requested(tmp_path):
    f = write_junit(tmp_path/'s.xml', ('broken',), ('failed',))
    db = tmp_path/'qa.db'
    assert cli_main(['ingest','--project','p','--build-id','b1','--junit',str(f),'--db',str(db)]) == 0
    assert cli_main(['ingest','--project','p','--build-id','b2','--junit',str(f),'--db',str(db),'--fail-on-gate']) == 1


def test_api_csv_filters_project(monkeypatch, tmp_path):
    db = tmp_path / "hub.sqlite3"
    monkeypatch.setenv("QUALITY_HUB_DB", str(db))
    for project in ("Billing", "Onboarding"):
        report = tmp_path / f"{project}.xml"
        report.write_text('<testsuite><testcase name="check"/></testsuite>', encoding="utf-8")
        ingest(db_path=db, project=project, build_id=f"{project}-001", junit=[report])

    response = TestClient(app).get("/api/analytics/export.csv", params={"project": "Billing"})
    assert response.status_code == 200
    assert "Billing-001" in response.text
    assert "Onboarding-001" not in response.text


def test_hub_never_exposes_synthetic_runs_in_detail_endpoint(tmp_path, monkeypatch):
    path = tmp_path/'qa.xml'
    path.write_text('<testsuite><testcase name="fake" classname="x"/></testsuite>')
    db = tmp_path/'db.sqlite'
    record = ingest(project='demo', build_id='synthetic-test', junit=[path], db_path=db, origin='synthetic')
    monkeypatch.setenv('QUALITY_HUB_DB', str(db))
    with TestClient(app) as client:
        assert client.get(f"/api/analytics/runs/{record['id']}").status_code == 404
        assert client.get('/api/analytics/overview').json()['current'] is None
