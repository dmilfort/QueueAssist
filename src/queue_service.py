from src.models import (
    QueueEntry,
    Recommendation,
    ReviewDecision,
    ServiceCategory,
    CustomerStatus,
    ReviewStatus,
)

from src.rules import (
    classify_request,
    recommend_route,
    recommend_next_customer,
)

from src.audit import AuditService
from src.database import Database
from src.ai_agent import AIAgent


ALLOWED_TRANSITIONS = {
    CustomerStatus.WAITING: {
        CustomerStatus.BEING_ASSISTED,
        CustomerStatus.ESCALATED,
    },
    CustomerStatus.BEING_ASSISTED: {
        CustomerStatus.WAITING,
        CustomerStatus.ESCALATED,
        CustomerStatus.COMPLETED,
    },
    CustomerStatus.ESCALATED: {
        CustomerStatus.WAITING,
        CustomerStatus.BEING_ASSISTED,
    },
    CustomerStatus.COMPLETED: set(),
}


class QueueService:

    def __init__(self, database=None, ai_agent=None):
        self.database = database
        self.ai_agent = ai_agent

        if self.database is not None:

            self._entries = {
                entry.entry_id: entry
                for entry in self.database.load_entries()
            }

            self._recommendations = {
                recommendation.recommendation_id:
                    recommendation
                for recommendation in
                self.database.load_recommendations()
            }

            self._decisions = (
                self.database.load_decisions()
            )

            self.audit = AuditService(
                self.database.load_audit_events()
            )

        else:
            self._entries = {}
            self._recommendations = {}
            self._decisions = []
            self.audit = AuditService()

    # --------------------------------------------------
    # Database Persistence
    # --------------------------------------------------

    def _persist(self):
        if self.database is not None:
            self.database.save_state(
                self._entries.values(),
                self._recommendations.values(),
                self._decisions,
                self.audit.get_events()
            )

    # --------------------------------------------------
    # Customer Check-In
    # --------------------------------------------------

    def check_in(
        self,
        display_name,
        visit_reason,
        actor_id="demo_employee"
    ):
        display_name = display_name.strip()
        visit_reason = visit_reason.strip()

        if not display_name:
            raise ValueError("Customer name is required.")

        if not visit_reason:
            raise ValueError("Visit reason is required.")

        if len(display_name) > 80:
            raise ValueError("Customer name is too long.")

        if len(visit_reason) > 500:
            raise ValueError("Visit reason is too long.")

        validator = AIAgent.__new__(AIAgent)

        if validator.contains_sensitive_data(
            display_name + " " + visit_reason
        ):
            raise ValueError(
                "Potential sensitive information detected. "
                "Use synthetic customer information only."
            )

        entry = QueueEntry(
            display_name=display_name,
            visit_reason=visit_reason,
        )

        self._entries[entry.entry_id] = entry

        self.audit.record(
            actor_id,
            entry.entry_id,
            "CUSTOMER_CHECKED_IN",
            "Synthetic customer ticket created.",
        )

        self._persist()

        return entry

    # --------------------------------------------------
    # Queue Retrieval
    # --------------------------------------------------

    def get_entry(self, entry_id):
        if entry_id not in self._entries:
            raise ValueError("Customer ticket not found.")

        return self._entries[entry_id]

    def get_queue(self, include_completed=False):
        entries = list(self._entries.values())

        if not include_completed:
            entries = [
                entry for entry in entries
                if entry.status != CustomerStatus.COMPLETED
            ]

        return sorted(
            entries,
            key=lambda entry: entry.check_in_at
        )

    # --------------------------------------------------
    # Customer Classification
    # --------------------------------------------------

    def classify_customer(self, entry_id):
        entry = self.get_entry(entry_id)

        if entry.status == CustomerStatus.COMPLETED:
            raise ValueError("Customer ticket is completed.")

        if self.ai_agent is not None:

            recommendation = self.ai_agent.classify(
                entry.entry_id,
                entry.visit_reason
            )

        else:
            category = classify_request(entry.visit_reason)

            recommendation = Recommendation(
                entry_id=entry_id,
                kind="Classification",
                candidate_value=category.value,
                explanation=(
                    "Rule-based classification of the "
                    "stated visit reason. Employee review "
                    "is required."
                ),
                reason_reference=entry.visit_reason,
                rule_id="CLASS-01",
            )

        self._recommendations[
            recommendation.recommendation_id
        ] = recommendation

        entry.review_status = ReviewStatus.PENDING
        entry.version += 1

        self.audit.record(
            "system",
            entry_id,
            "CLASSIFICATION_RECOMMENDED",
            (
                f"{recommendation.rule_id}: "
                f"{recommendation.candidate_value}"
            )
        )

        self._persist()

        return recommendation

    # --------------------------------------------------
    # Employee Classification Review
    # --------------------------------------------------

    def review_classification(
        self,
        recommendation_id,
        selected_category=None,
        actor_id="demo_employee",
        reject=False
    ):
        if recommendation_id not in self._recommendations:
            raise ValueError("Recommendation not found.")

        recommendation = self._recommendations[
            recommendation_id
        ]

        if recommendation.kind != "Classification":
            raise ValueError("Invalid recommendation type.")

        if recommendation.review_status != ReviewStatus.PENDING:
            raise ValueError("Recommendation already reviewed.")

        entry = self.get_entry(recommendation.entry_id)

        if entry.status == CustomerStatus.COMPLETED:
            raise ValueError("Customer ticket is completed.")

        if reject:
            review_status = ReviewStatus.REJECTED
            category = entry.category

        else:
            category = ServiceCategory(
                selected_category
                if selected_category is not None
                else recommendation.candidate_value
            )

            if category == ServiceCategory.UNKNOWN:
                raise ValueError(
                    "Select a supported service category."
                )

            if category.value == recommendation.candidate_value:
                review_status = ReviewStatus.ACCEPTED
            else:
                review_status = ReviewStatus.CORRECTED

            entry.category = category

        entry.review_status = review_status
        entry.version += 1

        recommendation.review_status = review_status

        decision = ReviewDecision(
            recommendation_id=recommendation_id,
            actor_id=actor_id,
            action=review_status.value,
            selected_value=category.value,
        )

        self._decisions.append(decision)

        self.audit.record(
            actor_id,
            entry.entry_id,
            "CLASSIFICATION_REVIEWED",
            f"{review_status.value}: {category.value}",
        )

        self._persist()

        return entry

    # --------------------------------------------------
    # Service Routing Recommendations
    # --------------------------------------------------

    def suggest_route(self, entry_id):
        entry = self.get_entry(entry_id)

        if entry.status == CustomerStatus.COMPLETED:
            raise ValueError("Customer ticket is completed.")

        recommendation = recommend_route(entry)

        self._recommendations[
            recommendation.recommendation_id
        ] = recommendation

        self.audit.record(
            "system",
            entry_id,
            "ROUTING_RECOMMENDED",
            recommendation.rule_id
        )

        self._persist()

        return recommendation

    # --------------------------------------------------
    # Next Customer Recommendation
    # --------------------------------------------------

    def suggest_next(self):
        recommendation = recommend_next_customer(
            self.get_queue()
        )

        if recommendation is not None:

            self._recommendations[
                recommendation.recommendation_id
            ] = recommendation

            self.audit.record(
                "system",
                recommendation.entry_id,
                "NEXT_CUSTOMER_RECOMMENDED",
                recommendation.rule_id
            )

            self._persist()

        return recommendation

    # --------------------------------------------------
    # Recommendation History
    # --------------------------------------------------

    def get_recommendations(self, entry_id=None):
        recommendations = list(
            self._recommendations.values()
        )

        if entry_id is None:
            return recommendations

        return [
            recommendation
            for recommendation in recommendations
            if recommendation.entry_id == entry_id
        ]

    # --------------------------------------------------
    # Customer Status Management
    # --------------------------------------------------

    def update_status(
        self,
        entry_id,
        new_status,
        actor_id="demo_employee",
        escalation_reason=""
    ):
        entry = self.get_entry(entry_id)
        new_status = CustomerStatus(new_status)

        if new_status not in ALLOWED_TRANSITIONS[entry.status]:
            raise ValueError(
                f"Cannot change status from "
                f"{entry.status.value} to {new_status.value}."
            )

        if new_status == CustomerStatus.ESCALATED:
            if not escalation_reason.strip():
                raise ValueError(
                    "An escalation reason is required."
                )

            validator = AIAgent.__new__(AIAgent)

            if validator.contains_sensitive_data(
                escalation_reason
            ):
                raise ValueError(
                    "Use synthetic escalation information only."
                )

            entry.escalation_reason = escalation_reason.strip()

        previous_status = entry.status

        entry.status = new_status
        entry.version += 1

        self.audit.record(
            actor_id,
            entry_id,
            "STATUS_UPDATED",
            f"{previous_status.value} -> {new_status.value}",
        )

        self._persist()

        return entry

    # --------------------------------------------------
    # Employee Decision History
    # --------------------------------------------------

    def get_review_decisions(self):
        return list(self._decisions)

    # --------------------------------------------------
    # Dashboard Statistics
    # --------------------------------------------------

    def get_statistics(self):
        entries = list(self._entries.values())

        return {
            "waiting": sum(
                e.status == CustomerStatus.WAITING
                for e in entries
            ),
            "being_assisted": sum(
                e.status == CustomerStatus.BEING_ASSISTED
                for e in entries
            ),
            "escalated": sum(
                e.status == CustomerStatus.ESCALATED
                for e in entries
            ),
            "completed": sum(
                e.status == CustomerStatus.COMPLETED
                for e in entries
            ),
        }


