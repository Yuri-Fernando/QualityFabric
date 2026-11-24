"""Contract checks use the generated OpenAPI document. No private service calls."""
from apps.demo_crm.main import app


def test_openapi_exposes_expected_routes_and_schemas():
    contract = app.openapi()
    assert contract["openapi"].startswith("3.")
    paths = contract["paths"]
    for url, method in [
        ("/api/v1/accounts", "post"),
        ("/api/v1/accounts", "get"),
        ("/api/v1/accounts/{account_id}/invoices", "get"),
        ("/api/v1/health", "get"),
    ]:
        assert method in paths[url]
    schema = contract["components"]["schemas"]["AccountCreate"]
    assert {"full_name", "email", "plan"}.issubset(set(schema["required"]))
    assert paths["/api/v1/accounts"]["post"]["responses"]["201"]
