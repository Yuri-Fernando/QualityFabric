import json
from pathlib import Path
from qualityfabric.analytics import ingest
from tools.export_dashboard import make_snapshot


def test_offline_dashboard_embeds_actual_evidence_and_labels_snapshot(tmp_path):
    report = tmp_path/'j.xml'
    report.write_text('<testsuite><testcase classname="qa" name="real-case" time="0.01"/></testsuite>')
    db = tmp_path/'hub.db'
    ingest(project='myapp', build_id='test-build', junit=[report], db_path=db)
    out = make_snapshot(db=db, target=tmp_path/'preview.html')
    content=out.read_text(encoding='utf-8')
    assert 'test-build' in content and 'OFFLINE SNAPSHOT' in content
    assert 'QUALITYFABRIC' in content and 'real-case' in content
    assert 'file://' not in content
