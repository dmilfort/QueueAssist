
import pytest
import sqlite3

from src.database import Database
from src.queue_service import QueueService
from src.models import (
    CustomerStatus,
    ServiceCategory,
    ReviewStatus,
)


@pytest.fixture
def database(tmp_path):
    return Database(tmp_path / "test_queueassist.db")


def test_database_creation(database):
    with database.connect() as connection:

        rows = connection.execute("""
            SELECT name FROM sqlite_master
            WHERE type = 'table'
        """).fetchall()

    tables = {row["name"] for row in rows}

    assert "queue_entries" in tables
    assert "recommendations" in tables
    assert "review_decisions" in tables
    assert "audit_events" in tables


def test_customer_persistence(database):
    service = QueueService(database)

    entry = service.check_in(
        "Test Customer 001",
        "I want to upgrade."
    )

    restored = QueueService(database)

    saved_entry = restored.get_entry(entry.entry_id)

    assert saved_entry.display_name == "Test Customer 001"
    assert saved_entry.status == CustomerStatus.WAITING


def test_status_persistence(database):
    service = QueueService(database)

    entry = service.check_in(
        "Test Customer",
        "Device upgrade"
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.BEING_ASSISTED
    )

    restored = QueueService(database)

    assert restored.get_entry(entry.entry_id).status == (
        CustomerStatus.BEING_ASSISTED
    )


def test_classification_persistence(database):
    service = QueueService(database)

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

    restored = QueueService(database)

    saved_entry = restored.get_entry(entry.entry_id)

    assert saved_entry.category == (
        ServiceCategory.TROUBLESHOOTING
    )

    assert saved_entry.review_status == (
        ReviewStatus.ACCEPTED
    )


def test_recommendation_persistence(database):
    service = QueueService(database)

    entry = service.check_in(
        "Test Customer",
        "I want to upgrade."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    restored = QueueService(database)

    recommendations = restored.get_recommendations(
        entry.entry_id
    )

    assert len(recommendations) == 1

    assert recommendations[0].recommendation_id == (
        recommendation.recommendation_id
    )


def test_review_decision_persistence(database):
    service = QueueService(database)

    entry = service.check_in(
        "Test Customer",
        "I want to upgrade."
    )

    recommendation = service.classify_customer(
        entry.entry_id
    )

    service.review_classification(
        recommendation.recommendation_id
    )

    restored = QueueService(database)

    decisions = restored.get_review_decisions()

    assert len(decisions) == 1
    assert decisions[0].action == "Accepted"


def test_audit_persistence(database):
    service = QueueService(database)

    entry = service.check_in(
        "Test Customer",
        "Device setup"
    )

    restored = QueueService(database)

    events = restored.audit.get_events(entry.entry_id)

    assert len(events) == 1
    assert events[0].event_type == "CUSTOMER_CHECKED_IN"


def test_completed_customer_persistence(database):
    service = QueueService(database)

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

    restored = QueueService(database)

    assert len(restored.get_queue()) == 0
    assert len(restored.get_queue(True)) == 1


def test_no_duplicate_records(database):
    service = QueueService(database)

    entry = service.check_in(
        "Test Customer",
        "Device upgrade"
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.BEING_ASSISTED
    )

    restored = QueueService(database)

    assert len(restored.get_queue()) == 1
    assert len(restored.audit.get_events()) == 2


def test_escalation_persistence(database):
    service = QueueService(database)

    entry = service.check_in(
        "Test Customer",
        "Account assistance"
    )

    service.update_status(
        entry.entry_id,
        CustomerStatus.ESCALATED,
        escalation_reason="Supervisor review required."
    )

    restored = QueueService(database)

    saved_entry = restored.get_entry(entry.entry_id)

    assert saved_entry.status == CustomerStatus.ESCALATED

    assert saved_entry.escalation_reason == (
        "Supervisor review required."
    )


def test_parameterized_queries(database):
    service = QueueService(database)

    entry = service.check_in(
        "Test Customer",
        "Customer's phone needs troubleshooting."
    )

    restored = QueueService(database)

    assert restored.get_entry(entry.entry_id).visit_reason == (
        "Customer's phone needs troubleshooting."
    )


def test_transaction_rollback(database):
    with pytest.raises(sqlite3.IntegrityError):

        with database.connect() as connection:

            connection.execute("""
                INSERT INTO queue_entries
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                "test-id",
                "Test Customer",
                "Device setup",
                "2026-01-01T00:00:00+00:00",
                "Needs Review",
                "Waiting",
                "Pending Review",
                "",
                1
            ))

            connection.execute("""
                INSERT INTO audit_events
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                "event-id",
                "demo_employee",
                "nonexistent-entry",
                "TEST_EVENT",
                "Invalid reference",
                "2026-01-01T00:00:00+00:00"
            ))

    assert database.load_entries() == []


def test_routing_persistence(database):
    service = QueueService(database)

    entry = service.check_in(
        "Test Customer",
        "Device upgrade"
    )

    recommendation = service.suggest_route(
        entry.entry_id
    )

    restored = QueueService(database)

    recommendations = restored.get_recommendations(
        entry.entry_id
    )

    assert len(recommendations) == 1

    assert recommendations[0].recommendation_id == (
        recommendation.recommendation_id
    )
