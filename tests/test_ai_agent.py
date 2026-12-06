import json
import pytest

from unittest.mock import Mock

from src.ai_agent import AIAgent
from src.queue_service import QueueService
from src.models import ServiceCategory, ReviewStatus


@pytest.fixture
def mock_client():
    return Mock()


@pytest.fixture
def agent(mock_client):
    return AIAgent(client=mock_client)


def set_response(client, category, explanation):
    client.models.generate_content.return_value.text = (
        json.dumps({
            "category": category,
            "explanation": explanation
        })
    )


def test_valid_ai_classification(agent, mock_client):
    set_response(
        mock_client,
        "Troubleshooting",
        "The customer reports a device malfunction."
    )

    recommendation = agent.classify(
        "test-entry",
        "My phone is not working."
    )

    assert recommendation.candidate_value == (
        "Troubleshooting"
    )

    assert recommendation.rule_id == "AI-GEMINI-01"


def test_ai_requires_review(agent, mock_client):
    set_response(
        mock_client,
        "Device Upgrade",
        "The customer wants a newer device."
    )

    recommendation = agent.classify(
        "test-entry",
        "I want a newer phone."
    )

    assert recommendation.review_status == (
        ReviewStatus.PENDING
    )


def test_invalid_category_fallback(agent, mock_client):
    set_response(
        mock_client,
        "Unsupported Category",
        "Invalid classification."
    )

    recommendation = agent.classify(
        "test-entry",
        "I want to upgrade."
    )

    assert recommendation.rule_id == "FALLBACK-01"

    assert recommendation.candidate_value == (
        ServiceCategory.UPGRADE.value
    )


def test_malformed_json_fallback(agent, mock_client):
    mock_client.models.generate_content.return_value.text = (
        "This is not JSON."
    )

    recommendation = agent.classify(
        "test-entry",
        "I want to upgrade."
    )

    assert recommendation.rule_id == "FALLBACK-01"


def test_api_failure_fallback(agent, mock_client):
    mock_client.models.generate_content.side_effect = (
        RuntimeError("Simulated API failure")
    )

    recommendation = agent.classify(
        "test-entry",
        "My phone is not working."
    )

    assert recommendation.rule_id == "FALLBACK-01"

    assert recommendation.candidate_value == (
        ServiceCategory.TROUBLESHOOTING.value
    )


def test_missing_client(agent):
    agent.client = None

    recommendation = agent.classify(
        "test-entry",
        "I want to upgrade."
    )

    assert recommendation.rule_id == "FALLBACK-01"


def test_ambiguous_request(agent, mock_client):
    set_response(
        mock_client,
        "Needs Review",
        "The customer has not specified a service need."
    )

    recommendation = agent.classify(
        "test-entry",
        "I need help."
    )

    assert recommendation.candidate_value == "Needs Review"


def test_empty_input(agent, mock_client):
    recommendation = agent.classify(
        "test-entry",
        ""
    )

    assert recommendation.candidate_value == "Needs Review"

    mock_client.models.generate_content.assert_not_called()


def test_sensitive_input_blocked(agent, mock_client):
    recommendation = agent.classify(
        "test-entry",
        "My email is test@example.com"
    )

    assert recommendation.rule_id == "MANUAL-01"

    mock_client.models.generate_content.assert_not_called()


def test_missing_explanation(agent, mock_client):
    set_response(
        mock_client,
        "Device Upgrade",
        ""
    )

    recommendation = agent.classify(
        "test-entry",
        "I want to upgrade."
    )

    assert recommendation.rule_id == "FALLBACK-01"


def test_long_input_blocked(agent, mock_client):
    recommendation = agent.classify(
        "test-entry",
        "a" * 501
    )

    assert recommendation.rule_id == "MANUAL-01"

    mock_client.models.generate_content.assert_not_called()


def test_ai_does_not_modify_category(agent, mock_client):
    set_response(
        mock_client,
        "Device Upgrade",
        "The customer wants a newer device."
    )

    service = QueueService(ai_agent=agent)

    entry = service.check_in(
        "Test Customer",
        "I want a newer phone."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    assert recommendation.candidate_value == "Device Upgrade"

    assert entry.category == ServiceCategory.UNKNOWN


def test_employee_overrides_ai(agent, mock_client):
    set_response(
        mock_client,
        "Purchase",
        "The customer is interested in a device."
    )

    service = QueueService(ai_agent=agent)

    entry = service.check_in(
        "Test Customer",
        "I want a newer phone."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    service.review_classification(
        recommendation.recommendation_id,
        ServiceCategory.UPGRADE
    )

    assert entry.category == ServiceCategory.UPGRADE

    assert entry.review_status == ReviewStatus.CORRECTED


def test_sensitive_check_in_rejected():
    service = QueueService()

    with pytest.raises(ValueError):
        service.check_in(
            "Test Customer",
            "My email is test@example.com"
        )


def test_sensitive_output_rejected(agent, mock_client):
    set_response(
        mock_client,
        "Account Assistance",
        "Contact test@example.com."
    )

    recommendation = agent.classify(
        "test-entry",
        "I need account assistance."
    )

    assert recommendation.rule_id == "FALLBACK-01"
