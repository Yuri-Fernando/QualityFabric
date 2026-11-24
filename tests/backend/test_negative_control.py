"""A planted billing defect must be detectable; tests alone should not be ceremonial."""
from sqlalchemy import text


def test_quality_oracle_detects_planted_duplicate_invoice(client, db_session, headers, payload):
    response = client.post('/api/v1/accounts', headers={**headers, 'X-Demo-Fault': 'duplicate_invoice'}, json=payload)
    assert response.status_code == 201
    with db_session.bind.connect() as conn:
        dupes = conn.execute(text("SELECT COUNT(*) FROM (SELECT account_id FROM invoices GROUP BY account_id HAVING COUNT(*)>1) d")).scalar_one()
    assert dupes == 1, 'QA SQL oracle did not detect the planted billing defect'
