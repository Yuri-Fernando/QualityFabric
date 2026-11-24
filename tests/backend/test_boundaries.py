"""Boundary-value, equivalence-class, security-negative and data-integrity checks."""
import pytest
from sqlalchemy import text


@pytest.mark.functional
@pytest.mark.parametrize('name,valid', [
    ('A', False), (' A ', False), ('AB', True), (' A B ', True),
    ('A' * 100, True), ('A' * 101, False), ('   ', False),
])
def test_name_boundary_equivalence(client, headers, payload, name, valid):
    response = client.post('/api/v1/accounts', headers=headers, json={**payload, 'full_name': name})
    assert response.status_code == (201 if valid else 422), response.text
    if valid:
        assert response.json()['full_name'] == name.strip()


@pytest.mark.functional
@pytest.mark.parametrize('email,valid', [
    ('not-an-email', False), ('a@b', False), ('with spaces@example.test', False),
    ('', False), ('bob@example.test', True), (' BOB@EXAMPLE.TEST ', True),
])
def test_email_equivalence(client, headers, payload, email, valid):
    result = client.post('/api/v1/accounts', headers=headers, json={**payload, 'email': email})
    assert result.status_code == (201 if valid else 422), result.text
    if valid:
        assert result.json()['email'] == email.strip().lower()


@pytest.mark.functional
@pytest.mark.parametrize('plan', ['free', 'premium', 'PRO', '', None, 99])
def test_invalid_plan_is_rejected(client, headers, payload, plan):
    result = client.post('/api/v1/accounts', headers=headers, json={**payload, 'plan': plan})
    assert result.status_code == 422


@pytest.mark.security
@pytest.mark.parametrize('path', ['/api/v1/accounts', '/api/v1/metrics', '/api/v1/mock/salesforce/accounts/whatever',
                                       '/api/v1/mock/cbill/subscriptions/whatever'])
def test_protected_routes_deny_unauthenticated_requests(client, path):
    assert client.get(path).status_code == 401


@pytest.mark.integration
def test_failed_validation_has_no_side_effects(client, db_session, headers, payload):
    payload['email'] = 'invalid@@'
    assert client.post('/api/v1/accounts', headers=headers, json=payload).status_code == 422
    for table in ('accounts', 'invoices', 'crm_records', 'billing_records', 'audit_events'):
        assert db_session.execute(text(f'SELECT count(*) FROM {table}')).scalar_one() == 0


@pytest.mark.integration
def test_duplicate_replay_preserves_single_audit_event(client, db_session, headers, payload):
    h = {**headers, 'Idempotency-Key': 'idem-audit-stability'}
    assert client.post('/api/v1/accounts', headers=h, json=payload).status_code == 201
    assert client.post('/api/v1/accounts', headers=h, json=payload).status_code == 200
    for table in ('accounts', 'invoices', 'crm_records', 'billing_records', 'audit_events', 'idempotency_records'):
        assert db_session.execute(text(f'SELECT count(*) FROM {table}')).scalar_one() == 1


@pytest.mark.functional
def test_list_boundaries_and_unknown_id(client, headers):
    assert client.get('/api/v1/accounts?limit=0', headers=headers).status_code == 422
    assert client.get('/api/v1/accounts?limit=101', headers=headers).status_code == 422
    assert client.get('/api/v1/accounts/does-not-exist', headers=headers).status_code == 404


@pytest.mark.integration
def test_mock_crm_and_billing_contract_shape(client, headers, payload):
    created = client.post('/api/v1/accounts', headers=headers, json=payload)
    assert created.status_code == 201
    account = created.json()
    crm = client.get(f"/api/v1/mock/salesforce/accounts/{account['id']}", headers=headers)
    billing = client.get(f"/api/v1/mock/cbill/subscriptions/{account['id']}", headers=headers)
    assert crm.status_code == 200 and billing.status_code == 200
    assert crm.json() == {'Id': account['crm_record_id'], 'AccountId': account['id'], '_mock': True}
    assert billing.json() == {'id': account['billing_record_id'], 'account_id': account['id'],
                              'amount_cents': account['amount_cents'], '_mock': True}
