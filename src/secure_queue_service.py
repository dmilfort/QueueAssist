from src.queue_service import QueueService

from src.security import (
    SecurityService,
    Permission,
    AuthorizationError,
)

from src.models import (
    CustomerStatus,
    ServiceCategory,
    ReviewStatus,
    ReviewDecision,
)

from src.rules import ROUTING_RULES


APPROVED_ROUTES = sorted({
    route[1]
    for route in ROUTING_RULES.values()
    if route[1] != "Employee Review Required"
})


class SecureQueueService(QueueService):

    def __init__(
        self,
        database=None,
        ai_agent=None,
        actor_id="demo_employee"
    ):

        super().__init__(
            database=database,
            ai_agent=ai_agent
        )

        self.security = SecurityService()
        self.set_actor(actor_id)

    def set_actor(self, actor_id):

        self.current_user = self.security.get_user(
            actor_id
        )

    def _authorize(self, permission, entry_id=""):

        try:

            self.security.require_permission(
                self.current_user.user_id,
                permission
            )

        except AuthorizationError:

            self.audit.record(
                self.current_user.user_id,
                entry_id,
                "AUTHORIZATION_DENIED",
                Permission(permission).value
            )

            # Only persist ticket-linked denial events
            # because the database requires a valid ticket.
            if entry_id in self._entries:
                self._persist()

            raise

    def _actor(self, actor_id=None):

        if (
            actor_id is not None
            and actor_id != self.current_user.user_id
        ):
            raise AuthorizationError(
                "Actor identity does not match "
                "the current session."
            )

        return self.current_user.user_id

    # Customer Check-In
    

    def check_in(
        self,
        display_name,
        visit_reason,
        actor_id=None
    ):

        self._authorize(Permission.CHECK_IN)

        return super().check_in(
            display_name,
            visit_reason,
            actor_id=self._actor(actor_id)
        )

    # Queue Access

    def get_queue(self, include_completed=False):

        self._authorize(Permission.VIEW_QUEUE)

        return super().get_queue(
            include_completed=include_completed
        )

    def get_entry(self, entry_id):

        self._authorize(
            Permission.VIEW_QUEUE,
            entry_id
        )

        return super().get_entry(entry_id)

    # Classification

    def classify_customer(self, entry_id):

        self._authorize(
            Permission.GENERATE_RECOMMENDATION,
            entry_id
        )

        entry = self.get_entry(entry_id)

        if entry.status == CustomerStatus.COMPLETED:
            raise ValueError(
                "Customer ticket is completed."
            )

        pending = [
            rec for rec in self.get_recommendations(entry_id)
            if rec.kind == "Classification"
            and rec.review_status == ReviewStatus.PENDING
        ]

        if pending:
            return pending[-1]

        return super().classify_customer(entry_id)

    def review_classification(
        self,
        recommendation_id,
        selected_category=None,
        actor_id=None,
        reject=False
    ):

        recommendation = self._recommendations.get(
            recommendation_id
        )

        if recommendation is None:
            raise ValueError("Recommendation not found.")

        self._authorize(
            Permission.REVIEW_CLASSIFICATION,
            recommendation.entry_id
        )

        actor = self._actor(actor_id)

        entry = super().review_classification(
            recommendation_id,
            selected_category=selected_category,
            actor_id=actor,
            reject=reject
        )

        # Pending routing recommendations become
        # invalid after a classification review.
        for rec in self.get_recommendations(entry.entry_id):

            if (
                rec.kind == "Routing"
                and rec.review_status == ReviewStatus.PENDING
            ):

                rec.review_status = ReviewStatus.REJECTED

                self.audit.record(
                    "system",
                    entry.entry_id,
                    "ROUTING_INVALIDATED",
                    rec.recommendation_id
                )

        self._persist()

        return entry

    # Routing Recommendations

    def suggest_route(self, entry_id):

        self._authorize(
            Permission.GENERATE_RECOMMENDATION,
            entry_id
        )

        entry = self.get_entry(entry_id)

        if entry.status == CustomerStatus.COMPLETED:
            raise ValueError(
                "Customer ticket is completed."
            )

        if entry.category == ServiceCategory.UNKNOWN:

            raise ValueError(
                "Review the classification before routing."
            )

        if entry.review_status not in (
            ReviewStatus.ACCEPTED,
            ReviewStatus.CORRECTED
        ):

            raise ValueError(
                "An approved classification is required."
            )

        pending = [
            rec for rec in self.get_recommendations(entry_id)
            if rec.kind == "Routing"
            and rec.review_status == ReviewStatus.PENDING
        ]

        if pending:
            return pending[-1]

        return super().suggest_route(entry_id)

    def review_routing(
        self,
        recommendation_id,
        selected_route=None,
        reject=False,
        actor_id=None
    ):

        recommendation = self._recommendations.get(
            recommendation_id
        )

        if recommendation is None:

            raise ValueError(
                "Recommendation not found."
            )

        self._authorize(
            Permission.REVIEW_ROUTING,
            recommendation.entry_id
        )

        actor = self._actor(actor_id)

        if recommendation.kind != "Routing":

            raise ValueError(
                "Invalid recommendation type."
            )

        if recommendation.review_status != ReviewStatus.PENDING:

            raise ValueError(
                "Recommendation is no longer pending."
            )

        entry = self.get_entry(
            recommendation.entry_id
        )

        if entry.status == CustomerStatus.COMPLETED:

            raise ValueError(
                "Customer ticket is completed."
            )

        if entry.review_status not in (
            ReviewStatus.ACCEPTED,
            ReviewStatus.CORRECTED
        ):

            raise ValueError(
                "Classification requires employee review."
            )

        current_rule = ROUTING_RULES.get(entry.category)

        if (
            current_rule is None
            or recommendation.rule_id != current_rule[0]
            or recommendation.candidate_value != current_rule[1]
        ):

            raise ValueError(
                "Routing recommendation is outdated."
            )

        if reject:

            status = ReviewStatus.REJECTED
            final_route = ""

        else:

            final_route = (
                selected_route
                if selected_route is not None
                else recommendation.candidate_value
            )

            if final_route not in APPROVED_ROUTES:

                raise ValueError(
                    "Unsupported service assignment."
                )

            if final_route == recommendation.candidate_value:

                status = ReviewStatus.ACCEPTED

            else:

                status = ReviewStatus.OVERRIDDEN

        recommendation.review_status = status

        decision = ReviewDecision(
            recommendation_id=recommendation_id,
            actor_id=actor,
            action=status.value,
            selected_value=final_route,
        )

        self._decisions.append(decision)

        self.audit.record(
            actor,
            entry.entry_id,
            "ROUTING_REVIEWED",
            f"{status.value}: {final_route or 'No assignment'}"
        )

        self._persist()

        return decision

    # Next Customer

    def suggest_next(self):

        self._authorize(
            Permission.GENERATE_RECOMMENDATION
        )

        return super().suggest_next()

    # Status Management

    def update_status(
        self,
        entry_id,
        new_status,
        actor_id=None,
        escalation_reason=""
    ):

        self._authorize(
            Permission.UPDATE_STATUS,
            entry_id
        )

        actor = self._actor(actor_id)

        entry = self.get_entry(entry_id)

        new_status = CustomerStatus(new_status)

        if new_status == CustomerStatus.ESCALATED:

            self._authorize(
                Permission.ESCALATE,
                entry_id
            )

        if entry.status == CustomerStatus.ESCALATED:

            self._authorize(
                Permission.RESOLVE_ESCALATION,
                entry_id
            )

        return super().update_status(
            entry_id,
            new_status,
            actor_id=actor,
            escalation_reason=escalation_reason
        )

    # Restricted Audit Access

    def get_audit_events(self, entry_id=None):

        self._authorize(
            Permission.VIEW_AUDIT,
            entry_id or ""
        )

        return self.audit.get_events(entry_id)

    def get_review_decisions(self):

        self._authorize(Permission.VIEW_AUDIT)

        return super().get_review_decisions()
