
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4


def current_time():
    return datetime.now(timezone.utc).isoformat()


def generate_id():
    return uuid4().hex[:12]


class ServiceCategory(str, Enum):
    GENERAL = "General Inquiry"
    PURCHASE = "Purchase"
    UPGRADE = "Device Upgrade"
    ACTIVATION = "Activation"
    ACCOUNT = "Account Assistance"
    TROUBLESHOOTING = "Troubleshooting"
    RETURN = "Return or Exchange"
    SETUP = "Device Setup"
    UNKNOWN = "Needs Review"


class CustomerStatus(str, Enum):
    WAITING = "Waiting"
    BEING_ASSISTED = "Being Assisted"
    ESCALATED = "Escalated"
    COMPLETED = "Completed"


class ReviewStatus(str, Enum):
    PENDING = "Pending Review"
    ACCEPTED = "Accepted"
    CORRECTED = "Corrected"
    OVERRIDDEN = "Overridden"
    REJECTED = "Rejected"


@dataclass
class QueueEntry:
    display_name: str
    visit_reason: str
    entry_id: str = field(default_factory=generate_id)
    check_in_at: str = field(default_factory=current_time)
    category: ServiceCategory = ServiceCategory.UNKNOWN
    status: CustomerStatus = CustomerStatus.WAITING
    review_status: ReviewStatus = ReviewStatus.PENDING
    escalation_reason: str = ""
    version: int = 1


@dataclass
class Recommendation:
    entry_id: str
    kind: str
    candidate_value: str
    explanation: str
    reason_reference: str
    rule_id: str = ""
    recommendation_id: str = field(default_factory=generate_id)
    review_status: ReviewStatus = ReviewStatus.PENDING
    created_at: str = field(default_factory=current_time)


@dataclass
class ReviewDecision:
    recommendation_id: str
    actor_id: str
    action: str
    selected_value: str
    decision_id: str = field(default_factory=generate_id)
    timestamp: str = field(default_factory=current_time)


@dataclass
class AuditEvent:
    actor_id: str
    entry_id: str
    event_type: str
    details: str
    event_id: str = field(default_factory=generate_id)
    timestamp: str = field(default_factory=current_time)
