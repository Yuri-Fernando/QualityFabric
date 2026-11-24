"""Run SQL assurance checks against DATABASE_URL (or the default local SQLite)."""
import sys
from sqlalchemy import text
from apps.demo_crm.db import build_engine

CHECKS = {
    "orphan_invoice": "SELECT COUNT(*) FROM invoices i LEFT JOIN accounts a ON a.id=i.account_id WHERE a.id IS NULL",
    "amount_mismatch": "SELECT COUNT(*) FROM invoices i JOIN billing_records b ON b.account_id=i.account_id WHERE i.amount_cents<>b.monthly_amount_cents",
    "missing_integration": "SELECT COUNT(*) FROM accounts a LEFT JOIN crm_records c ON c.account_id=a.id LEFT JOIN billing_records b ON b.account_id=a.id WHERE c.id IS NULL OR b.id IS NULL",
    "duplicate_invoice": "SELECT COUNT(*) FROM (SELECT account_id FROM invoices GROUP BY account_id HAVING COUNT(*)>1) x",
    "duplicate_email": "SELECT COUNT(*) FROM (SELECT lower(email) FROM accounts GROUP BY lower(email) HAVING COUNT(*)>1) x",
}


def run():
    engine = build_engine()
    try:
        with engine.connect() as conn:
            failures = 0
            for name, sql in CHECKS.items():
                count = conn.execute(text(sql)).scalar_one()
                print(f"{'FAIL' if count else 'PASS'} {name}: {count}")
                failures += int(count > 0)
    finally:
        engine.dispose()
    return failures


if __name__ == '__main__':
    try:
        sys.exit(1 if run() else 0)
    except Exception as error:
        print(f"ERROR: Database unavailable or schema missing: {error}", file=sys.stderr)
        sys.exit(2)
