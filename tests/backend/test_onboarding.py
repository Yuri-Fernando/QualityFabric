import pytest
from sqlalchemy import text


@pytest.mark.functional
def test_complete_onboarding_and_sql_integrity(client, db_session, headers, payload):
    created = client.post("/api/v1/accounts", headers=headers, json=payload)
    assert created.status_code == 201, created.text
    data = created.json()
    assert data["amount_cents"] == 9900
    assert data["status"] == "active"
    assert data["crm_record_id"] and data["billing_record_id"]
    retrieved = client.get(f"/api/v1/accounts/{data['id']}", headers=headers)
    assert retrieved.status_code == 200
    assert retrieved.json() == data
    invoices = client.get(f"/api/v1/accounts/{data['id']}/invoices", headers=headers)
    assert len(invoices.json()) == 1
    assert invoices.json()[0]["amount_cents"] == 9900
    with db_session.bind.connect() as conn:
        row = conn.execute(text("""
            SELECT a.email, c.id crm_id, b.monthly_amount_cents, i.amount_cents
              FROM accounts a
              JOIN crm_records c ON c.account_id=a.id
              JOIN billing_records b ON b.account_id=a.id
              JOIN invoices i ON i.account_id=a.id
             WHERE a.id=:id
        """), {"id": data["id"]}).mappings().one()
    assert row["email"] == payload["email"]
    assert row["crm_id"] == data["crm_record_id"]
    assert row["monthly_amount_cents"] == row["amount_cents"] == 9900


@pytest.mark.functional
def test_bad_email_returns_422(client, headers, payload):
    payload["email"] = "not-an-email"
    response = client.post("/api/v1/accounts", headers=headers, json=payload)
    assert response.status_code == 422


@pytest.mark.functional
def test_duplicate_email_is_409(client, headers, payload):
    assert client.post("/api/v1/accounts", headers=headers, json=payload).status_code == 201
    response = client.post("/api/v1/accounts", headers=headers, json=payload)
    assert response.status_code == 409


@pytest.mark.integration
def test_idempotency_replay_does_not_duplicate_billing(client, headers, payload):
    h = {**headers, "Idempotency-Key": "key-123"}
    first = client.post("/api/v1/accounts", headers=h, json=payload)
    second = client.post("/api/v1/accounts", headers=h, json=payload)
    assert first.status_code == 201
    assert second.status_code == 200
    assert first.json() == second.json()
    metrics = client.get("/api/v1/metrics", headers=headers).json()
    assert metrics == {"accounts": 1, "invoices": 1, "billing_total_cents": 9900}


@pytest.mark.integration
def test_idempotency_key_cannot_change_payload(client, headers, payload):
    h = {**headers, "Idempotency-Key": "same-key"}
    assert client.post("/api/v1/accounts", headers=h, json=payload).status_code == 201
    payload["plan"] = "basic"
    response = client.post("/api/v1/accounts", headers=h, json=payload)
    assert response.status_code == 409


@pytest.mark.integration
@pytest.mark.parametrize("fault", ["crm_unavailable", "billing_unavailable"])
def test_mock_provider_failure_rolls_back_local_transaction(client, headers, payload, fault):
    response = client.post("/api/v1/accounts", headers={**headers, "X-Demo-Fault": fault}, json=payload)
    assert response.status_code == 503
    metrics = client.get("/api/v1/metrics", headers=headers).json()
    assert metrics["accounts"] == 0
    assert metrics["invoices"] == 0


@pytest.mark.functional
def test_plan_prices_and_case_normalization(client, headers, payload):
    prices = {"basic": 4900, "pro": 9900, "enterprise": 19900}
    for idx, (plan, amount) in enumerate(prices.items()):
        request = {**payload, "email": f"User{idx}@Example.TEST", "plan": plan}
        result = client.post("/api/v1/accounts", headers=headers, json=request)
        assert result.status_code == 201, result.text
        assert result.json()["amount_cents"] == amount
        assert result.json()["email"] == request["email"].lower()


@pytest.mark.security
def test_unauthorized_request_is_401(client, payload):
    assert client.post("/api/v1/accounts", json=payload).status_code == 401
    assert client.get("/api/v1/accounts").status_code == 401
    assert client.get("/api/v1/metrics", headers={"X-API-Key": "wrong"}).status_code == 401


@pytest.mark.security
def test_nonexistent_account_is_404(client, headers):
    assert client.get("/api/v1/accounts/nonexistent", headers=headers).status_code == 404
    assert client.get("/api/v1/accounts/nonexistent/invoices", headers=headers).status_code == 404
