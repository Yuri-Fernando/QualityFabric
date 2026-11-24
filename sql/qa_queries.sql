-- Portable queries: PostgreSQL and SQLite. Use synthetic data only.
-- Q1. Invoices without an account (must be zero).
SELECT i.id FROM invoices i LEFT JOIN accounts a ON a.id=i.account_id WHERE a.id IS NULL;
-- Q2. Billing amount mismatch (must be zero).
SELECT a.id,a.email,i.amount_cents,b.monthly_amount_cents
FROM accounts a JOIN invoices i ON i.account_id=a.id
JOIN billing_records b ON b.account_id=a.id
WHERE i.amount_cents <> b.monthly_amount_cents;
-- Q3. Accounts without CRM or billing sync (must be zero).
SELECT a.id,a.email FROM accounts a
LEFT JOIN crm_records c ON c.account_id=a.id
LEFT JOIN billing_records b ON b.account_id=a.id
WHERE c.id IS NULL OR b.id IS NULL;
-- Q4. Duplicate invoice cardinality (must be zero).
SELECT account_id,COUNT(*) AS invoice_count FROM invoices GROUP BY account_id HAVING COUNT(*) > 1;
-- Q5. Duplicate emails normalized to lower-case (must be zero).
SELECT lower(email),COUNT(*) FROM accounts GROUP BY lower(email) HAVING COUNT(*)>1;
-- Q6. Audit evidence for completed account creation.
SELECT a.id,a.email,COUNT(e.id) AS events FROM accounts a
LEFT JOIN audit_events e ON e.account_id=a.id AND e.event_type='account.created'
GROUP BY a.id,a.email;
