"""Static repository self-check. No external calls and no inflated pass counts."""
import json
import py_compile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
  'README.md', 'INSTALLATION.md', 'MASTER-INDEX.md',
  'apps/demo_crm/main.py', 'apps/demo_crm/static/index.html',
  'packages/qa-core/src/fixtures.ts', 'tests/support/fixtures.ts', 'playwright.config.ts',
  'tests/backend/test_onboarding.py', 'tests/e2e/onboarding.spec.ts',
  'tests/api/accounts.spec.ts', 'tests/accessibility/a11y.spec.ts',
  'postman/QualityFabric.postman_collection.json',
  '.github/workflows/quality.yml', 'docs/TRACEABILITY.md',
  'skills/quality-fabric/SKILL.md', 'tools/ai_test_designer.py',
  'qualityfabric/analytics.py', 'qualityfabric/cli.py', 'apps/quality_hub/main.py',
  'apps/quality_hub/static/hub.js',
  'docs/DASHBOARD-GUIDE.md',
]


def main():
    errors = []
    for name in REQUIRED:
        if not (ROOT / name).is_file():
            errors.append(f'Missing required file: {name}')
    source_dirs = ('apps', 'qualityfabric', 'scripts', 'tests', 'tools')
    for directory in source_dirs:
        for path in (ROOT / directory).rglob('*.py'):
            try:
                py_compile.compile(str(path), doraise=True)
            except Exception as err:
                errors.append(f'{path.relative_to(ROOT)}: {err}')
    for path in [ROOT/'package.json', *list(ROOT.glob('postman/*.json'))]:
        try:
            json.loads(path.read_text(encoding='utf-8'))
        except Exception as err:
            errors.append(f'{path.relative_to(ROOT)} JSON: {err}')
    collection=json.loads((ROOT / 'postman/QualityFabric.postman_collection.json').read_text(encoding='utf-8'))
    if len(collection['item']) < 8:
        errors.append('Insufficient Postman collection scenarios')
    print(f"Static validation: {len(REQUIRED)} essential artifacts + Python syntax + JSON + Postman")
    for err in errors:
        print('FAIL',err)
    if errors:
        raise SystemExit(1)
    print('PASS static checks (not a substitute for browser/API execution)')


if __name__ == '__main__':
    main()
