---
name: quality-fabric
description: Reusable quality engineering practices for Playwright, API, SQL, Jira and evidence-driven risk-based testing.
---

# QualityFabric QA Skill

Use this skill when asked to design, implement, review or execute QA in a codebase.

## Workflow

1. Read the requirements and code. Confirm which parts are real services vs mocks.
2. Derive acceptance criteria and a risk matrix; prioritize money, idempotency, data consistency and security.
3. Design the smallest high-signal checks per layer: unit/contract, API, DB, web UI, integration, accessibility and performance where relevant.
4. Use the shared `ApiClient`, fixtures and assertions; build domain-specific Page Objects.
5. Generate only synthetic or approved masked data; do not hard-code tokens or commit personal data.
6. Execute actual tests; capture exact commands, versions, results and evidence paths. Never invent test passes, coverage, tickets or links.
7. For a defect: record preconditions, steps, expected, actual, impact, severity, evidence and requirement ID.
8. Propose remediations without silently changing the SUT; require user authorization before production writes or Jira posts.
9. Run `tools/gate.py` with the real JUnit XML outputs. Investigate failures rather than hiding them through retries.
10. Report remaining gaps, environmental limits and next test to automate.

## Agent collaboration

`@architect`: risk model/contract/interfaces → `@dev`: instrument SUT → `@qa`: tests/evidence → `@devops`: CI/observability → human sign-off. Each stage has a clear deliverable.

## Hard rules

Do not claim Salesforce or Cbill experience based on mocks. Do not execute load tests against third-party targets without consent. Do not run `--send` in Jira bridge unless explicitly approved. LLM test ideas are hypotheses until reviewed and run.

## Extension v2 — QA Analytics dashboard (read-only agent workflow)

The `qualityfabric/` Python package imports test runner artifacts from **any** software project and can be used independently of TelecomFlow. For an authorized local repository:

1. Run the suite with JUnit XML. Do not synthesize a runner output.
2. Import using `python -m qualityfabric.cli ingest --project NAME --build-id SHA --junit FILE [--coverage FILE]`.
3. Read `python -m qualityfabric.cli summary --project NAME` or the read-only endpoint `GET /api/analytics/overview`.
4. Prefer `reports/QualityFabric-Dashboard.html` to share a sanitized static evidence snapshot.
5. Report missing k6/defects/coverage as *not measured*, never zero, and never create tickets / call external systems without authorization.

For implementation specifics see `docs/DASHBOARD-GUIDE.md` and `docs/INTEGRATION-OTHER-PROJECTS.md`.
