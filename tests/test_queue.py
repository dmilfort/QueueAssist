
import pytest

from src.queue_service import QueueService
from src.models import (
    CustomerStatus,
    ServiceCategory,
    ReviewStatus,
)


@pytest.fixture
def service():
    return QueueService()


def test_customer_check_in(service):
    entry = service.check_in(
        "Test Customer 001",
        "My phone is not working."
    )

    assert entry.status == CustomerStatus.WAITING
    assert len(service.get_queue()) == 1


def test_empty_name(service):
    with pytest.raises(ValueError):
        service.check_in("", "Device upgrade")


def test_empty_reason(service):
    with pytest.raises(ValueError):
        service.check_in("Test Customer", "")


def test_classification_requires_review(service):
    entry = service.check_in(
        "Test Customer",
        "My phone is not working."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    assert recommendation.candidate_value == (
        ServiceCategory.TROUBLESHOOTING.value
    )

    assert entry.category == ServiceCategory.UNKNOWN
    assert recommendation.review_status == ReviewStatus.PENDING


def test_accept_classification(service):
    entry = service.check_in(
        "Test Customer",
        "My phone is not working."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    service.review_classification(
        recommendation.recommendation_id
    )

    assert entry.category == ServiceCategory.TROUBLESHOOTING
    assert entry.review_status == ReviewStatus.ACCEPTED


def test_employee_correction(service):
    entry = service.check_in(
        "Test Customer",
        "My phone is not working."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    service.review_classification(
        recommendation.recommendation_id,
        ServiceCategory.SETUP
    )

    assert entry.category == ServiceCategory.SETUP
    assert entry.review_status == ReviewStatus.CORRECTED


def test_employee_rejection(service):
    entry = service.check_in(
        "Test Customer",
        "I want to upgrade."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    service.review_classification(
        recommendation.recommendation_id,
        reject=True
    )

    assert entry.category == ServiceCategory.UNKNOWN
    assert entry.review_status == ReviewStatus.REJECTED


def test_status_update(service):
    entry = service.check_in(
        "Test Customer",
        "Device upgrade"
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.BEING_ASSISTED
    )

    assert entry.status == CustomerStatus.BEING_ASSISTED


def test_completed_customer_removed(service):
    entry = service.check_in(
        "Test Customer",
        "Device upgrade"
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.BEING_ASSISTED
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.COMPLETED
    )

    assert len(service.get_queue()) == 0
    assert len(service.get_queue(True)) == 1


def test_invalid_status_transition(service):
    entry = service.check_in(
        "Test Customer",
        "Device upgrade"
    )

    with pytest.raises(ValueError):
        service.update_status(
            entry.entry_id,
            CustomerStatus.COMPLETED
        )


def test_escalation(service):
    entry = service.check_in(
        "Test Customer",
        "Account assistance"
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.ESCALATED,
        escalation_reason="Supervisor review required."
    )

    assert entry.status == CustomerStatus.ESCALATED
    assert entry.escalation_reason != ""


def test_escalation_requires_reason(service):
    entry = service.check_in(
        "Test Customer",
        "Account assistance"
    )

    with pytest.raises(ValueError):
        service.update_status(
            entry.entry_id,
            CustomerStatus.ESCALATED
        )


def test_queue_order(service):
    first = service.check_in(
        "Test Customer 001", "Device upgrade"
    )

    service.check_in(
        "Test Customer 002", "Device setup"
    )

    recommendation = service.suggest_next()

    assert recommendation.entry_id == first.entry_id
    assert first.status == CustomerStatus.WAITING


def test_audit_logging(service):
    entry = service.check_in(
        "Test Customer",
        "Device upgrade"
    )

    events = service.audit.get_events(entry.entry_id)

    assert len(events) == 1
    assert events[0].event_type == "CUSTOMER_CHECKED_IN"


def test_unknown_customer(service):
    with pytest.raises(ValueError):
        service.get_entry("invalid-id")


def test_statistics(service):
    service.check_in("Test Customer", "Device upgrade")

    statistics = service.get_statistics()

    assert statistics["waiting"] == 1
    assert statistics["completed"] == 0
