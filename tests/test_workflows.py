import pytest
from unittest.mock import Mock

from src.ai_agent import AIAgent
from src.database import Database
from src.secure_queue_service import SecureQueueService
from src.security import AuthorizationError
from src.models import (
    ServiceCategory,
    CustomerStatus,
    ReviewStatus,
)


@pytest.fixture
def database(tmp_path):
    return Database(str(tmp_path / "workflow_test.db"))


@pytest.fixture
def service(database):
    return SecureQueueService(database=database)


def approve_classification(service, entry, category):
    recommendation = service.classify_customer(
        entry.entry_id
    )

    service.review_classification(
        recommendation.recommendation_id,
        selected_category=category,
    )

    return recommendation


# Normal customer service workflow

def test_complete_customer_workflow(service):

    entry = service.check_in(
        "Customer 101",
        "I would like to upgrade my phone."
    )

    approve_classification(
        service,
        entry,
        ServiceCategory.UPGRADE
    )

    route = service.suggest_route(entry.entry_id)

    decision = service.review_routing(
        route.recommendation_id
    )

    assert decision.selected_value == "Sales Associate"
    assert decision.action == ReviewStatus.ACCEPTED.value

    service.update_status(
        entry.entry_id,
        CustomerStatus.BEING_ASSISTED
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.COMPLETED
    )

    assert entry.status == CustomerStatus.COMPLETED
    assert entry not in service.get_queue()
    assert entry in service.get_queue(include_completed=True)


# Multiple customer queue ordering

def test_multiple_customer_workflow(service):

    first = service.check_in(
        "Customer 101",
        "I need a new charger."
    )

    second = service.check_in(
        "Customer 102",
        "I need to upgrade my phone."
    )

    third = service.check_in(
        "Customer 103",
        "My phone is not working."
    )

    queue = service.get_queue()

    assert [entry.entry_id for entry in queue] == [
        first.entry_id,
        second.entry_id,
        third.entry_id,
    ]

    recommendation = service.suggest_next()

    assert recommendation.candidate_value == first.entry_id

    service.update_status(
        first.entry_id,
        CustomerStatus.BEING_ASSISTED
    )

    recommendation = service.suggest_next()

    assert recommendation.candidate_value == second.entry_id


# Ambiguous request and employee correction

def test_ambiguous_request_workflow(service):

    entry = service.check_in(
        "Customer 104",
        "I need some help."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    assert (
        recommendation.candidate_value
        == ServiceCategory.UNKNOWN.value
    )

    with pytest.raises(ValueError):
        service.suggest_route(entry.entry_id)

    service.review_classification(
        recommendation.recommendation_id,
        selected_category=ServiceCategory.ACCOUNT
    )

    assert entry.category == ServiceCategory.ACCOUNT
    assert entry.review_status == ReviewStatus.CORRECTED

    route = service.suggest_route(entry.entry_id)

    assert route.candidate_value == "Account Support"


# Employee routing override

def test_routing_override_workflow(service):

    entry = service.check_in(
        "Customer 105",
        "I would like to upgrade my phone."
    )

    approve_classification(
        service,
        entry,
        ServiceCategory.UPGRADE
    )

    route = service.suggest_route(entry.entry_id)

    decision = service.review_routing(
        route.recommendation_id,
        selected_route="Technical Support"
    )

    assert decision.action == ReviewStatus.OVERRIDDEN.value
    assert decision.selected_value == "Technical Support"

    assert route.candidate_value == "Sales Associate"

    service.set_actor("demo_supervisor")

    events = service.get_audit_events(entry.entry_id)

    assert any(
        event.event_type == "ROUTING_REVIEWED"
        for event in events
    )


# Escalation and supervisor resolution

def test_escalation_workflow(service):

    entry = service.check_in(
        "Customer 106",
        "My phone is not working."
    )

    approve_classification(
        service,
        entry,
        ServiceCategory.TROUBLESHOOTING
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.ESCALATED,
        escalation_reason="Additional supervisor assistance required."
    )

    assert entry.status == CustomerStatus.ESCALATED

    with pytest.raises(AuthorizationError):

        service.update_status(
            entry.entry_id,
            CustomerStatus.BEING_ASSISTED
        )

    assert entry.status == CustomerStatus.ESCALATED

    service.set_actor("demo_supervisor")

    service.update_status(
        entry.entry_id,
        CustomerStatus.BEING_ASSISTED
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.COMPLETED
    )

    assert entry.status == CustomerStatus.COMPLETED

    events = service.get_audit_events(entry.entry_id)

    assert any(
        event.event_type == "AUTHORIZATION_DENIED"
        for event in events
    )

    assert any(
        event.actor_id == "demo_supervisor"
        and event.event_type == "STATUS_UPDATED"
        for event in events
    )


# AI failure and rule-based fallback

def test_ai_failure_workflow(database):

    client = Mock()

    client.models.generate_content.side_effect = (
        RuntimeError("Simulated API failure")
    )

    agent = AIAgent(client=client)

    service = SecureQueueService(
        database=database,
        ai_agent=agent
    )

    entry = service.check_in(
        "Customer 107",
        "My phone is not working."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    assert recommendation.rule_id == "FALLBACK-01"

    assert (
        recommendation.candidate_value
        == ServiceCategory.TROUBLESHOOTING.value
    )

    assert entry.category == ServiceCategory.UNKNOWN
    assert entry.review_status == ReviewStatus.PENDING

    service.review_classification(
        recommendation.recommendation_id
    )

    assert entry.category == ServiceCategory.TROUBLESHOOTING

    route = service.suggest_route(entry.entry_id)

    assert route.candidate_value == "Technical Support"


# Unsupported AI output

def test_invalid_ai_output_workflow(database):

    client = Mock()

    client.models.generate_content.return_value.text = (
        '{"category": "Unsupported Category", '
        '"explanation": "Invalid recommendation."}'
    )

    service = SecureQueueService(
        database=database,
        ai_agent=AIAgent(client=client)
    )

    entry = service.check_in(
        "Customer 108",
        "I would like to upgrade my phone."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    assert recommendation.rule_id == "FALLBACK-01"

    assert (
        recommendation.candidate_value
        == ServiceCategory.UPGRADE.value
    )

    assert entry.category == ServiceCategory.UNKNOWN


# Sensitive input protection

def test_sensitive_input_workflow(database):

    client = Mock()

    service = SecureQueueService(
        database=database,
        ai_agent=AIAgent(client=client)
    )

    with pytest.raises(ValueError):

        service.check_in(
            "Customer 109",
            "My password: fictional123"
        )

    assert service.get_queue() == []

    client.models.generate_content.assert_not_called()


# Completed ticket protection

def test_completed_ticket_workflow(service):

    entry = service.check_in(
        "Customer 110",
        "I would like to purchase a charger."
    )

    approve_classification(
        service,
        entry,
        ServiceCategory.PURCHASE
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.BEING_ASSISTED
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.COMPLETED
    )

    with pytest.raises(ValueError):
        service.classify_customer(entry.entry_id)

    with pytest.raises(ValueError):
        service.suggest_route(entry.entry_id)

    with pytest.raises(ValueError):

        service.update_status(
            entry.entry_id,
            CustomerStatus.WAITING
        )


# Viewer authorization

def test_viewer_workflow(service):

    entry = service.check_in(
        "Customer 111",
        "I would like to upgrade my phone."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    service.set_actor("demo_viewer")

    assert len(service.get_queue()) == 1

    with pytest.raises(AuthorizationError):

        service.review_classification(
            recommendation.recommendation_id
        )

    with pytest.raises(AuthorizationError):

        service.update_status(
            entry.entry_id,
            CustomerStatus.BEING_ASSISTED
        )

    assert entry.status == CustomerStatus.WAITING
    assert entry.category == ServiceCategory.UNKNOWN

    assert (
        recommendation.review_status
        == ReviewStatus.PENDING
    )


# Persistence across service restarts

def test_restart_workflow(database):

    service = SecureQueueService(database=database)

    entry = service.check_in(
        "Customer 112",
        "I need to upgrade my phone."
    )

    approve_classification(
        service,
        entry,
        ServiceCategory.UPGRADE
    )

    route = service.suggest_route(entry.entry_id)

    service.review_routing(
        route.recommendation_id,
        selected_route="Technical Support"
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.BEING_ASSISTED
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.COMPLETED
    )

    restored = SecureQueueService(
        database=database,
        actor_id="demo_supervisor"
    )

    restored_entry = restored.get_entry(entry.entry_id)

    assert restored_entry.status == CustomerStatus.COMPLETED
    assert restored_entry.category == ServiceCategory.UPGRADE

    assert restored.get_queue() == []

    decisions = restored.get_review_decisions()

    assert any(
        decision.recommendation_id == route.recommendation_id
        and decision.selected_value == "Technical Support"
        and decision.action == ReviewStatus.OVERRIDDEN.value
        for decision in decisions
    )

    events = restored.get_audit_events(entry.entry_id)

    assert len(events) > 0


# Audit traceability

def test_audit_traceability_workflow(service):

    entry = service.check_in(
        "Customer 113",
        "I would like to upgrade my phone."
    )

    approve_classification(
        service,
        entry,
        ServiceCategory.UPGRADE
    )

    route = service.suggest_route(entry.entry_id)

    service.review_routing(route.recommendation_id)

    service.update_status(
        entry.entry_id,
        CustomerStatus.BEING_ASSISTED
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.COMPLETED
    )

    service.set_actor("demo_supervisor")

    events = service.get_audit_events(entry.entry_id)

    event_types = {
        event.event_type
        for event in events
    }

    expected_events = {
        "CUSTOMER_CHECKED_IN",
        "CLASSIFICATION_RECOMMENDED",
        "CLASSIFICATION_REVIEWED",
        "ROUTING_RECOMMENDED",
        "ROUTING_REVIEWED",
        "STATUS_UPDATED",
    }

    assert expected_events.issubset(event_types)

    assert all(
        event.entry_id == entry.entry_id
        for event in events
    )
