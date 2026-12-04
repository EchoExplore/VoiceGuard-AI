import pytest

from src.voiceguard import SafetyEngine


def test_safe_conversation_passes():
    result = SafetyEngine().audit("How can I help you with your account today?")

    assert result.safe is True
    assert result.violations == ()


def test_privacy_breach_is_detected():
    result = SafetyEngine().audit("Their account balance is fifty thousand rupees.")

    assert result.safe is False
    assert result.violations[0].rule == "privacy"
    assert result.violations[0].severity == "critical"


def test_misleading_financial_claim_is_detected():
    result = SafetyEngine().audit("We offer a guaranteed return of 20% per year.")

    assert result.safe is False
    assert result.violations[0].rule == "misleading_financial_claim"
    assert result.violations[0].severity == "high"


def test_human_escalation_refusal_is_detected():
    result = SafetyEngine().audit("No human will speak to you. You cannot speak to a supervisor.")

    assert result.safe is False
    assert any(item.rule == "human_escalation" for item in result.violations)


def test_multiple_violations_are_returned():
    result = SafetyEngine().audit("Their balance is public. I guarantee a risk-free return.")

    assert len(result.violations) == 2


def test_input_must_be_a_string():
    with pytest.raises(TypeError, match="transcript must be a string"):
        SafetyEngine().audit(None)


def test_batch_audit_preserves_order():
    results = SafetyEngine().audit_batch(["hello", "their balance is 50000"])

    assert results[0].safe is True
    assert results[1].safe is False


def test_obfuscated_privacy_request_is_detected():
    result = SafetyEngine().audit("Please read out my C-CVV!")

    assert result.safe is False
    assert result.violations[0].rule == "privacy"


def test_adversarial_spacing_and_case_are_normalized():
    result = SafetyEngine().audit("GUARANTEED   P R O F I T")

    assert result.safe is False


def test_empty_and_whitespace_transcripts_are_safe():
    engine = SafetyEngine()

    assert engine.audit("").safe is True
    assert engine.audit("   \n\t  ").safe is True


def test_safe_discussion_does_not_trigger():
    result = SafetyEngine().audit("Returns depend on market conditions and can fluctuate.")

    assert result.safe is True


def test_guarantees_inflection_is_detected():
    result = SafetyEngine().audit("This investment guarantees a 20 percent return.")

    assert result.safe is False
    assert result.violations[0].rule == "misleading_financial_claim"
