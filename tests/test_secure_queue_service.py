import pytest

from src.secure_queue_service import SecureQueueService
from src.security import AuthorizationError
from src.models import (
    ServiceCategory,
    CustomerStatus,
    ReviewStatus,
)
from src.database import Database


@pytest.fixture
def service():

    return SecureQueueService()


@pytest.fixture
def approved_entry(service):

    entry = service.check_in(
        "Customer 001",
        "I want to upgrade my phone."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    service.review_classification(
        recommendation.recommendation_id,
        ServiceCategory.UPGRADE
    )

    return entry


def test_employee_check_in(service):

    entry = service.check_in(
        "Customer 001",
        "I want to upgrade."
    )

    assert entry.status == CustomerStatus.WAITING


def test_viewer_cannot_check_in(service):

    service.set_actor("demo_viewer")

    with pytest.raises(AuthorizationError):

        service.check_in(
            "Customer 001",
            "I want to upgrade."
        )


def test_viewer_can_read_queue(service):

    service.set_actor("demo_viewer")

    assert service.get_queue() == []


def test_viewer_cannot_classify(service, approved_entry):

    service.set_actor("demo_viewer")

    with pytest.raises(AuthorizationError):

        service.classify_customer(
            approved_entry.entry_id
        )


def test_viewer_cannot_route(service, approved_entry):

    service.set_actor("demo_viewer")

    with pytest.raises(AuthorizationError):

        service.suggest_route(
            approved_entry.entry_id
        )


def test_employee_can_accept_route(service, approved_entry):

    recommendation = service.suggest_route(
        approved_entry.entry_id
    )

    decision = service.review_routing(
        recommendation.recommendation_id
    )

    assert decision.action == ReviewStatus.ACCEPTED.value

    assert decision.selected_value == "Sales Associate"


def test_employee_can_override_route(service, approved_entry):

    recommendation = service.suggest_route(
        approved_entry.entry_id
    )

    decision = service.review_routing(
        recommendation.recommendation_id,
        selected_route="Technical Support"
    )

    assert decision.action == ReviewStatus.OVERRIDDEN.value

    assert decision.selected_value == "Technical Support"


def test_employee_can_reject_route(service, approved_entry):

    recommendation = service.suggest_route(
        approved_entry.entry_id
    )

    decision = service.review_routing(
        recommendation.recommendation_id,
        reject=True
    )

    assert decision.action == ReviewStatus.REJECTED.value

    assert decision.selected_value == ""


def test_invalid_route_rejected(service, approved_entry):

    recommendation = service.suggest_route(
        approved_entry.entry_id
    )

    with pytest.raises(ValueError):

        service.review_routing(
            recommendation.recommendation_id,
            selected_route="Unsupported Department"
        )


def test_duplicate_route_review_rejected(
    service,
    approved_entry
):

    recommendation = service.suggest_route(
        approved_entry.entry_id
    )

    service.review_routing(
        recommendation.recommendation_id
    )

    with pytest.raises(ValueError):

        service.review_routing(
            recommendation.recommendation_id
        )


def test_routing_requires_classification(service):

    entry = service.check_in(
        "Customer 001",
        "I need help."
    )

    with pytest.raises(ValueError):

        service.suggest_route(entry.entry_id)


def test_employee_can_escalate(service, approved_entry):

    service.update_status(
        approved_entry.entry_id,
        CustomerStatus.ESCALATED,
        escalation_reason="Supervisor assistance required."
    )

    assert approved_entry.status == CustomerStatus.ESCALATED


def test_employee_cannot_resolve_escalation(
    service,
    approved_entry
):

    service.update_status(
        approved_entry.entry_id,
        CustomerStatus.ESCALATED,
        escalation_reason="Supervisor assistance required."
    )

    with pytest.raises(AuthorizationError):

        service.update_status(
            approved_entry.entry_id,
            CustomerStatus.BEING_ASSISTED
        )


def test_supervisor_can_resolve_escalation(
    service,
    approved_entry
):

    service.update_status(
        approved_entry.entry_id,
        CustomerStatus.ESCALATED,
        escalation_reason="Supervisor assistance required."
    )

    service.set_actor("demo_supervisor")

    service.update_status(
        approved_entry.entry_id,
        CustomerStatus.BEING_ASSISTED
    )

    assert approved_entry.status == CustomerStatus.BEING_ASSISTED


def test_employee_cannot_view_audit(service):

    with pytest.raises(AuthorizationError):

        service.get_audit_events()


def test_supervisor_can_view_audit(service, approved_entry):

    service.set_actor("demo_supervisor")

    events = service.get_audit_events()

    assert len(events) > 0


def test_viewer_cannot_update_status(service, approved_entry):

    service.set_actor("demo_viewer")

    with pytest.raises(AuthorizationError):

        service.update_status(
            approved_entry.entry_id,
            CustomerStatus.BEING_ASSISTED
        )


def test_denied_action_is_audited(service, approved_entry):

    service.set_actor("demo_viewer")

    with pytest.raises(AuthorizationError):

        service.suggest_route(
            approved_entry.entry_id
        )

    service.set_actor("demo_supervisor")

    events = service.get_audit_events()

    assert any(
        event.event_type == "AUTHORIZATION_DENIED"
        for event in events
    )


def test_actor_impersonation_rejected(service):

    with pytest.raises(AuthorizationError):

        service.check_in(
            "Customer 001",
            "I want to upgrade.",
            actor_id="demo_supervisor"
        )


def test_stale_route_invalidated(service, approved_entry):

    route = service.suggest_route(
        approved_entry.entry_id
    )

    classification = service.classify_customer(
        approved_entry.entry_id
    )

    service.review_classification(
        classification.recommendation_id,
        ServiceCategory.TROUBLESHOOTING
    )

    with pytest.raises(ValueError):

        service.review_routing(
            route.recommendation_id
        )


def test_pending_classification_reused(service):

    entry = service.check_in(
        "Customer 001",
        "I want to upgrade."
    )

    first = service.classify_customer(entry.entry_id)
    second = service.classify_customer(entry.entry_id)

    assert (
        first.recommendation_id
        == second.recommendation_id
    )


def test_routing_decision_persists(tmp_path):

    database = Database(
        str(tmp_path / "secure_test.db")
    )

    service = SecureQueueService(database=database)

    entry = service.check_in(
        "Customer 001",
        "I want to upgrade."
    )

    classification = service.classify_customer(
        entry.entry_id
    )

    service.review_classification(
        classification.recommendation_id,
        ServiceCategory.UPGRADE
    )

    route = service.suggest_route(entry.entry_id)

    service.review_routing(
        route.recommendation_id
    )

    restored = SecureQueueService(
        database=database,
        actor_id="demo_supervisor"
    )

    decisions = restored.get_review_decisions()

    assert any(
        decision.recommendation_id
        == route.recommendation_id
        and decision.action == ReviewStatus.ACCEPTED.value
        for decision in decisions
    )
