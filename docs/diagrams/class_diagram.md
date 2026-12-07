# QueueAssist UML Class Diagram

## Overview

The class design separates customer queue operations, security,
AI processing, persistent storage, and audit logging.

```mermaid
classDiagram
    class QueueService {
        +check_in()
        +get_queue()
        +get_entry()
        +classify_customer()
        +review_classification()
        +suggest_route()
        +suggest_next()
        +update_status()
        +get_statistics()
    }

    class SecureQueueService {
        +set_actor()
        +review_routing()
        +get_audit_events()
        +get_review_decisions()
        -_authorize()
        -_actor()
    }

    class SecurityService {
        +get_user()
        +has_permission()
        +require_permission()
        +get_demo_users()
    }

    class User {
        +str user_id
        +str display_name
        +Role role
    }

    class AIAgent {
        +classify()
        +build_prompt()
        +validate_response()
        +contains_sensitive_data()
        +fallback()
        +manual_review()
    }

    class Database {
        +initialize()
        +connect()
        +save_state()
        +load_entries()
        +load_recommendations()
        +load_decisions()
        +load_audit_events()
    }

    class AuditService {
        +record()
        +get_events()
    }

    class QueueEntry {
        +str entry_id
        +str display_name
        +str visit_reason
        +ServiceCategory category
        +CustomerStatus status
        +ReviewStatus review_status
        +str check_in_at
        +str escalation_reason
        +int version
    }

    class Recommendation {
        +str recommendation_id
        +str entry_id
        +str kind
        +str candidate_value
        +str explanation
        +str reason_reference
        +str rule_id
        +ReviewStatus review_status
    }

    class ReviewDecision {
        +str decision_id
        +str recommendation_id
        +str actor_id
        +str action
        +str selected_value
        +str timestamp
    }

    class AuditEvent {
        +str event_id
        +str actor_id
        +str entry_id
        +str event_type
        +str details
        +str timestamp
    }

    QueueService <|-- SecureQueueService
    SecureQueueService --> SecurityService
    SecurityService --> User
    QueueService --> AIAgent
    QueueService --> Database
    QueueService --> AuditService
    QueueService --> QueueEntry
    QueueService --> Recommendation
    QueueService --> ReviewDecision
    AuditService --> AuditEvent

    QueueEntry "1" --> "0..*" Recommendation
    Recommendation "1" --> "0..*" ReviewDecision
    QueueEntry "1" --> "0..*" AuditEvent
```

## Design Principles

- Separation of concerns through specialized service classes.
- Inheritance to extend queue management with authorization.
- Encapsulation of business rules and database operations.
- Centralized role and permission definitions.
- Independent AI recommendation and human decision records.
- Persistent audit records for traceability.

The diagram presents the primary classes and selected operations
rather than every implementation detail.
