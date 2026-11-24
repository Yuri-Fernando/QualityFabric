# BR-001 - Onboarding TelecomFlow
When a valid customer is created, the system must create the local account, a CRM sync record,
a billing subscription and exactly one open invoice priced according to the selected plan.
The same Idempotency-Key replayed with the same payload must not create more invoices.
If CRM or billing is unavailable, local data must not be committed (mock scenario only).
Email addresses must be unique, normalized to lowercase and syntactically valid.
Protected business endpoints must require authentication.
