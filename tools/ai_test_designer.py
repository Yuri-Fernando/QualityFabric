"""AI-assisted test planning. Offline heuristic mode or explicit OpenAI-compatible opt-in.

No production/customer data. No autonomous approvals, code modifications or Jira writes.
"""
import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPT = (ROOT / 'prompts' / 'test-design-system.md').read_text(encoding='utf-8') if (ROOT / 'prompts' / 'test-design-system.md').exists() else 'Generate risk-based test cases as valid JSON.'


def sanitize(text: str) -> str:
    text = re.sub(r'(?i)(bearer\s+)[a-z0-9._-]+', r'\1[REDACTED]', text)
    text = re.sub(r'(?i)(api[_-]?key\s*[:=]\s*)[^\s,;]+', r'\1[REDACTED]', text)
    text = re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', '[EMAIL_REDACTED]', text)
    return text[:12000]


def offline_suggestions(spec: str):
    return {"mode": "offline_heuristic", "human_review_required": True,
            "requirements_excerpt": sanitize(spec)[:240], "test_ideas": [
        {"type": "positive", "title": "Valid input returns the expected business result", "priority": "P0"},
        {"type": "negative", "title": "Missing and invalid fields return controlled errors", "priority": "P0"},
        {"type": "integration", "title": "Provider failures do not leave inconsistent local records", "priority": "P0"},
        {"type": "data", "title": "SQL reconciliation matches CRM, billing and invoices", "priority": "P0"},
        {"type": "reliability", "title": "Repeated requests with one idempotency key do not duplicate charges", "priority": "P0"},
        {"type": "security", "title": "Protected resources reject requests without authorization", "priority": "P1"},
        {"type": "accessibility", "title": "Controls have accessible labels and usable keyboard flow", "priority": "P1"}
    ], "warning": "Heuristic suggestions are not AI model inference and are not auto-approved."}


def call_model(spec: str):
    base = os.getenv('AI_BASE_URL', '').rstrip('/')
    token = os.getenv('AI_API_KEY', '')
    model = os.getenv('AI_MODEL', '')
    if not base.startswith('https://') or not token or not model:
        raise ValueError('AI_BASE_URL (HTTPS), AI_API_KEY and AI_MODEL are mandatory for --llm')
    request_body = {"model": model, "temperature": 0.2,
                    "messages": [{"role": "system", "content": PROMPT},
                                 {"role": "user", "content": sanitize(spec)}]}
    req = urllib.request.Request(base + '/chat/completions', data=json.dumps(request_body).encode(),
       headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, method='POST')
    with urllib.request.urlopen(req, timeout=30) as res:
        output = json.load(res)
    raw = output['choices'][0]['message']['content']
    try:
        suggestions = json.loads(raw)
    except json.JSONDecodeError:
        raise ValueError('Model returned non-JSON: not accepted') from None
    if not isinstance(suggestions, dict) or not isinstance(suggestions.get('test_ideas'), list):
        raise ValueError('Response does not match required shape')
    return {"mode": "llm", "human_review_required": True,
            "test_ideas": suggestions['test_ideas'], "warning": "Not executed, verified or approved."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('requirements', type=Path)
    parser.add_argument('--llm', action='store_true', help='Explicitly send sanitized text to configured LLM API')
    parser.add_argument('--out', type=Path, default=ROOT / 'reports' / 'ai-test-ideas.json')
    args = parser.parse_args()
    spec = args.requirements.read_text(encoding='utf-8')
    result = call_model(spec) if args.llm else offline_suggestions(spec)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f'Wrote {args.out} — human review required; no tests executed.')


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        sys.exit(f'ERROR: {error}')
