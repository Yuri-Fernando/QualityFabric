.PHONY: setup serve test-backend test-web test-api test-postman test-sql ai-offline jira-preview quality
setup:
	python -m pip install -e '.[dev]'
	npm ci
serve:
	python -m uvicorn apps.demo_crm.main:app --reload --port 8000
quality:
	python -m scripts.run_quality
test-backend:
	python -m pytest tests/backend tests/contract -v
test-web:
	npx playwright test
test-api:
	npx playwright test tests/api
test-postman:
	npm run test:postman
test-sql:
	python -m tools.verify_db
ai-offline:
	python tools/ai_test_designer.py examples/requirements.md
jira-preview:
	python tools/jira_bridge.py docs/defects/BUG-001-example.json
