
import sqlite3

from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path

from src.models import (
    QueueEntry,
    Recommendation,
    ReviewDecision,
    AuditEvent,
    ServiceCategory,
    CustomerStatus,
    ReviewStatus,
)


class Database:

    def __init__(self, db_path="data/queueassist.db"):
        self.db_path = str(db_path)

        Path(self.db_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()

    @contextmanager
    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row

        try:
            connection.execute("PRAGMA foreign_keys = ON")

            yield connection

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def initialize(self):
        with self.connect() as connection:

            connection.executescript("""
                CREATE TABLE IF NOT EXISTS queue_entries (
                    entry_id TEXT PRIMARY KEY,
                    display_name TEXT NOT NULL,
                    visit_reason TEXT NOT NULL,
                    check_in_at TEXT NOT NULL,
                    category TEXT NOT NULL,
                    status TEXT NOT NULL,
                    review_status TEXT NOT NULL,
                    escalation_reason TEXT NOT NULL,
                    version INTEGER NOT NULL
                );

                CREATE TABLE IF NOT EXISTS recommendations (
                    recommendation_id TEXT PRIMARY KEY,
                    entry_id TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    candidate_value TEXT NOT NULL,
                    explanation TEXT NOT NULL,
                    reason_reference TEXT NOT NULL,
                    rule_id TEXT NOT NULL,
                    review_status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (entry_id)
                        REFERENCES queue_entries(entry_id)
                );

                CREATE TABLE IF NOT EXISTS review_decisions (
                    decision_id TEXT PRIMARY KEY,
                    recommendation_id TEXT NOT NULL,
                    actor_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    selected_value TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (recommendation_id)
                        REFERENCES recommendations(
                            recommendation_id
                        )
                );

                CREATE TABLE IF NOT EXISTS audit_events (
                    event_id TEXT PRIMARY KEY,
                    actor_id TEXT NOT NULL,
                    entry_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    details TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (entry_id)
                        REFERENCES queue_entries(entry_id)
                );
            """)

    def save_state(
        self,
        entries,
        recommendations,
        decisions,
        events
    ):
        """Persist related records in one transaction."""

        with self.connect() as connection:

            for entry in entries:
                connection.execute("""
                    INSERT INTO queue_entries (
                        entry_id, display_name,
                        visit_reason, check_in_at,
                        category, status, review_status,
                        escalation_reason, version
                    )
                    VALUES (
                        :entry_id, :display_name,
                        :visit_reason, :check_in_at,
                        :category, :status, :review_status,
                        :escalation_reason, :version
                    )
                    ON CONFLICT(entry_id) DO UPDATE SET
                        category = excluded.category,
                        status = excluded.status,
                        review_status = excluded.review_status,
                        escalation_reason =
                            excluded.escalation_reason,
                        version = excluded.version
                """, asdict(entry))

            for recommendation in recommendations:
                connection.execute("""
                    INSERT INTO recommendations (
                        recommendation_id, entry_id,
                        kind, candidate_value, explanation,
                        reason_reference, rule_id,
                        review_status, created_at
                    )
                    VALUES (
                        :recommendation_id, :entry_id,
                        :kind, :candidate_value, :explanation,
                        :reason_reference, :rule_id,
                        :review_status, :created_at
                    )
                    ON CONFLICT(recommendation_id)
                    DO UPDATE SET
                        review_status = excluded.review_status
                """, asdict(recommendation))

            for decision in decisions:
                connection.execute("""
                    INSERT INTO review_decisions (
                        decision_id, recommendation_id,
                        actor_id, action,
                        selected_value, timestamp
                    )
                    VALUES (
                        :decision_id, :recommendation_id,
                        :actor_id, :action,
                        :selected_value, :timestamp
                    )
                    ON CONFLICT(decision_id) DO NOTHING
                """, asdict(decision))

            for event in events:
                connection.execute("""
                    INSERT INTO audit_events (
                        event_id, actor_id, entry_id,
                        event_type, details, timestamp
                    )
                    VALUES (
                        :event_id, :actor_id, :entry_id,
                        :event_type, :details, :timestamp
                    )
                    ON CONFLICT(event_id) DO NOTHING
                """, asdict(event))

    def load_entries(self):
        with self.connect() as connection:
            rows = connection.execute("""
                SELECT * FROM queue_entries
                ORDER BY check_in_at
            """).fetchall()

        entries = []

        for row in rows:
            data = dict(row)

            data["category"] = ServiceCategory(
                data["category"]
            )

            data["status"] = CustomerStatus(
                data["status"]
            )

            data["review_status"] = ReviewStatus(
                data["review_status"]
            )

            entries.append(QueueEntry(**data))

        return entries

    def load_recommendations(self):
        with self.connect() as connection:
            rows = connection.execute("""
                SELECT * FROM recommendations
                ORDER BY created_at
            """).fetchall()

        recommendations = []

        for row in rows:
            data = dict(row)

            data["review_status"] = ReviewStatus(
                data["review_status"]
            )

            recommendations.append(
                Recommendation(**data)
            )

        return recommendations

    def load_decisions(self):
        with self.connect() as connection:
            rows = connection.execute("""
                SELECT * FROM review_decisions
                ORDER BY timestamp
            """).fetchall()

        return [
            ReviewDecision(**dict(row))
            for row in rows
        ]

    def load_audit_events(self):
        with self.connect() as connection:
            rows = connection.execute("""
                SELECT * FROM audit_events
                ORDER BY timestamp
            """).fetchall()

        return [
            AuditEvent(**dict(row))
            for row in rows
        ]
