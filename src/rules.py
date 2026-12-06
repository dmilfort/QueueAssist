
from src.models import (
    ServiceCategory,
    CustomerStatus,
    Recommendation,
)


CATEGORY_KEYWORDS = {
    ServiceCategory.TROUBLESHOOTING: [
        "not working", "broken", "no signal",
        "cannot call", "can't call", "troubleshoot",
        "not charging", "no service"
    ],
    ServiceCategory.RETURN: [
        "return", "exchange", "refund"
    ],
    ServiceCategory.UPGRADE: [
        "upgrade", "trade-in", "trade in"
    ],
    ServiceCategory.ACTIVATION: [
        "activate", "activation", "new line",
        "switch carrier", "port number"
    ],
    ServiceCategory.ACCOUNT: [
        "bill", "billing", "account",
        "payment", "plan change"
    ],
    ServiceCategory.SETUP: [
        "setup", "set up", "transfer data",
        "pair watch"
    ],
    ServiceCategory.PURCHASE: [
        "buy", "purchase", "accessory",
        "accessories", "charger", "phone case"
    ],
    ServiceCategory.GENERAL: [
        "question", "information",
        "store hours", "inquiry"
    ],
}


ROUTING_RULES = {
    ServiceCategory.GENERAL: (
        "R-01", "Available Associate"
    ),
    ServiceCategory.PURCHASE: (
        "R-02", "Sales Associate"
    ),
    ServiceCategory.UPGRADE: (
        "R-03", "Sales Associate"
    ),
    ServiceCategory.ACTIVATION: (
        "R-04", "Activation Specialist"
    ),
    ServiceCategory.ACCOUNT: (
        "R-05", "Account Support"
    ),
    ServiceCategory.TROUBLESHOOTING: (
        "R-06", "Technical Support"
    ),
    ServiceCategory.RETURN: (
        "R-07", "Returns Support"
    ),
    ServiceCategory.SETUP: (
        "R-08", "Device Support"
    ),
    ServiceCategory.UNKNOWN: (
        "R-09", "Employee Review Required"
    ),
}


def classify_request(visit_reason):
    """Return a rule-based candidate category."""

    reason = visit_reason.lower().strip()

    matches = [
        category
        for category, keywords in CATEGORY_KEYWORDS.items()
        if any(keyword in reason for keyword in keywords)
    ]

    if len(matches) == 1:
        return matches[0]

    # Missing, ambiguous, or unsupported requests
    # require employee review.
    return ServiceCategory.UNKNOWN


def recommend_route(entry):
    """Suggest a service route without modifying the queue."""

    rule_id, route = ROUTING_RULES[entry.category]

    return Recommendation(
        entry_id=entry.entry_id,
        kind="Routing",
        candidate_value=route,
        explanation=(
            f"Routing rule {rule_id} maps "
            f"{entry.category.value} to {route}."
        ),
        reason_reference=entry.visit_reason,
        rule_id=rule_id,
    )


def recommend_next_customer(entries):
    """Recommend the earliest waiting customer."""

    waiting = [
        entry for entry in entries
        if entry.status == CustomerStatus.WAITING
    ]

    if not waiting:
        return None

    next_entry = min(
        waiting,
        key=lambda entry: entry.check_in_at
    )

    return Recommendation(
        entry_id=next_entry.entry_id,
        kind="Next Customer",
        candidate_value=next_entry.entry_id,
        explanation=(
            "This customer has the earliest check-in "
            "time among waiting customers."
        ),
        reason_reference=next_entry.check_in_at,
        rule_id="R-10",
    )
