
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

    def __init__(self):
        self._entries = {}
        self._recommendations = {}
        self._decisions = []
        self.audit = AuditService()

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

        return entry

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

    def classify_customer(self, entry_id):
        entry = self.get_entry(entry_id)

        if entry.status == CustomerStatus.COMPLETED:
            raise ValueError("Customer ticket is completed.")

        category = classify_request(entry.visit_reason)

        recommendation = Recommendation(
            entry_id=entry_id,
            kind="Classification",
            candidate_value=category.value,
            explanation=(
                "Rule-based classification of the stated "
                "visit reason. Employee review is required."
            ),
            reason_reference=entry.visit_reason,
            rule_id="CLASS-01",
        )

        self._recommendations[
            recommendation.recommendation_id
        ] = recommendation

        self.audit.record(
            "system",
            entry_id,
            "CLASSIFICATION_RECOMMENDED",
            category.value,
        )

        return recommendation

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

        return entry

    def suggest_route(self, entry_id):
        entry = self.get_entry(entry_id)

        if entry.status == CustomerStatus.COMPLETED:
            raise ValueError("Customer ticket is completed.")

        return recommend_route(entry)

    def suggest_next(self):
        return recommend_next_customer(self.get_queue())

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

        return entry

    def get_review_decisions(self):
        return list(self._decisions)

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
