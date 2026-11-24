import json
from pathlib import Path
import pytest
from qualityfabric.ai_quality import evaluate_case, run


@pytest.mark.parametrize('case', json.loads((Path(__file__).resolve().parents[2] / 'examples/ai_quality_cases.json').read_text()))
def test_documented_ai_quality_fixture(case):
    assert evaluate_case(case)['passed'] is True


def test_gate_rejects_secret_token():
    case={'id':'secret','model_output':'secret_key=123', 'must_contain':[], 'must_not_contain':['secret_key=']}
    assert evaluate_case(case)['policy_violations']==['secret_key=']


def test_email_masking_detects_leakage():
    case={'id':'pii','model_output':'Contact: test@example.com', 'disallow_email':True}
    assert '<EMAIL_PATTERN>' in evaluate_case(case)['policy_violations']


def test_absent_expected_fact_fails():
    assert evaluate_case({'id':'fact','model_output':'foo','must_contain':['bar']})['missing_expected']==['bar']


def test_report_cannot_claim_live_model():
    report=run([{'id':'a','model_output':'ok','must_contain':['ok']}])
    assert report['live_model_invoked'] is False and report['pass_rate_pct']==100


def test_empty_suite_rejected():
    with pytest.raises(ValueError):
        run([])
