
import pytest

from src.rules import classify_request, recommend_route
from src.models import QueueEntry, ServiceCategory


@pytest.mark.parametrize(
    "reason, expected",
    [
        (
            "My phone is not working.",
            ServiceCategory.TROUBLESHOOTING
        ),
        (
            "I want to upgrade.",
            ServiceCategory.UPGRADE
        ),
        (
            "I want a refund.",
            ServiceCategory.RETURN
        ),
        (
            "I need to activate a new line.",
            ServiceCategory.ACTIVATION
        ),
        (
            "I need to set up my phone.",
            ServiceCategory.SETUP
        ),
        (
            "I want to buy a charger.",
            ServiceCategory.PURCHASE
        ),
        (
            "I need help.",
            ServiceCategory.UNKNOWN
        ),
        (
            "",
            ServiceCategory.UNKNOWN
        ),
        (
            "I want to return an accessory.",
            ServiceCategory.UNKNOWN
        ),
    ]
)
def test_classification(reason, expected):
    assert classify_request(reason) == expected


def test_routing_recommendation():
    entry = QueueEntry(
        display_name="Test Customer",
        visit_reason="My phone is not working.",
        category=ServiceCategory.TROUBLESHOOTING
    )

    recommendation = recommend_route(entry)

    assert recommendation.candidate_value == "Technical Support"
    assert recommendation.rule_id == "R-06"


def test_unknown_category_requires_review():
    entry = QueueEntry(
        display_name="Test Customer",
        visit_reason="I need help."
    )

    recommendation = recommend_route(entry)

    assert recommendation.candidate_value == (
        "Employee Review Required"
    )
