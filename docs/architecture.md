# QueueAssist Solution Architecture

## Architecture Overview

QueueAssist uses a modular, layered web application architecture
with a Streamlit presentation layer, Python application services,
an isolated AI adapter, deterministic business rules, and SQLite
persistence.

The architecture separates user interaction, authorization,
business logic, AI processing, and data storage.

## System Architecture Diagram

![System Architecture](diagrams/system_architecture.png)

The system architecture illustrates the relationships between
users, application components, the external AI provider,
and persistent storage.

## Implementation Layers

| Layer | Implementation | Responsibility |
|---|---|---|
| Presentation | app.py | User interaction and workflow controls |
| Authorization | src/security.py | Roles and permissions |
| Secure application service | src/secure_queue_service.py | Authorized operations and human oversight |
| Business logic | src/queue_service.py | Queue management and customer status |
| AI integration | src/ai_agent.py | Classification and output validation |
| Business rules | src/rules.py | Deterministic routing and fallback |
| Domain models | src/models.py | Application data structures |
| Audit logging | src/audit.py | Event recording |
| Persistence | src/database.py | SQLite storage operations |

## Component Responsibilities

### Streamlit User Interface

Provides customer check-in, dashboard statistics, active queue
management, recommendation review, customer history,
supervisor escalation, and audit visibility.

The interface adapts available operations according to the
selected demonstration identity.

### Secure Queue Service

Extends the core queue service with authorization checks,
recommendation review controls, routing overrides, and
supervisor-only escalation resolution.

### Security Service

Defines demonstration identities, roles, and permissions.

Authorization checks are performed within the application
service rather than relying exclusively on hidden interface
controls.

### Core Queue Service

Manages customer entries, arrival order, classification
recommendations, customer statuses, and persistence.

### AI Agent

Processes synthetic customer visit reasons using Google Gemini.

Generated classifications are validated against approved
service categories.

If AI processing fails or produces invalid output, the
application uses deterministic fallback behavior.

### Deterministic Rules

Provides keyword-based fallback classification, approved
routing recommendations, and first-in, first-out queue
recommendations.

### Audit Service

Records significant system actions, recommendation events,
employee decisions, and customer status changes.

### Database Service

Manages SQLite initialization, database connections,
persistent storage, and restoration of saved application data.

## UML Class Diagram

![UML Class Diagram](diagrams/class_diagram.png)

The class diagram describes the primary service classes,
domain models, and relationships within the application.

SecureQueueService extends QueueService through inheritance.

The core service coordinates AI processing, persistence,
audit logging, and domain objects.

## Data Architecture

The application stores four primary record types.

| Database Table | Purpose |
|---|---|
| queue_entries | Customer tickets and service status |
| recommendations | Classification and routing suggestions |
| review_decisions | Human recommendation decisions |
| audit_events | Significant application events |

Customer entries are associated with recommendations and
audit events.

Review decisions reference the recommendations being reviewed.

SQLite supports persistence across normal application restarts.

## Sequence Diagram

![Sequence Diagram](diagrams/sequence_diagram.png)

The sequence diagram illustrates the interaction between
an employee, the application interface, authorization,
classification services, routing rules, and persistence.

The AI component generates a candidate classification.
Human review determines whether the classification is accepted
or corrected.

Routing recommendations are generated from approved rules
and reviewed separately.

## Activity Diagram

![Activity Diagram](diagrams/activity_diagram.png)

The activity diagram illustrates the recommended customer
service workflow, including input validation, recommendation
review, routing decisions, escalation, and completion.

The workflow diagram simplifies internal implementation details.
Authorized status changes are not strictly dependent on
classification or routing approval.

## AI Integration Architecture

Google Gemini is used as an external classification provider.

The AI agent is responsible for:

- Preparing a bounded classification prompt.
- Restricting expected output to approved categories.
- Validating the returned response.
- Providing a classification explanation.
- Handling unavailable or invalid AI responses.
- Generating deterministic fallback recommendations.

The external AI service receives the synthetic visit reason
rather than the customer display name.

AI recommendations cannot independently execute routing
decisions or change customer status.

## Security Architecture

The prototype demonstrates three roles.

| Role | Authority |
|---|---|
| Employee | Check-in, recommendations, reviews, status updates, escalation |
| Supervisor | Employee operations, escalation resolution, audit access |
| Viewer | Read-only queue and history access |

The application enforces role permissions through the secure
application service.

Identity selection is simulated for demonstration purposes.
It is not equivalent to production authentication.

## Exception Handling

| Exception | Application Behavior |
|---|---|
| Missing required input | Reject check-in |
| Detected sensitive input | Reject or withhold input |
| AI service unavailable | Use deterministic fallback |
| Unsupported AI output | Reject output and use fallback |
| Ambiguous classification | Require employee review |
| Unauthorized operation | Deny operation |
| Invalid status transition | Reject status change |
| Escalated customer | Require supervisor resolution |
| Completed customer | Exclude from active queue |

## Architecture Decisions

| Decision | Rationale |
|---|---|
| Streamlit | Lightweight interactive prototype |
| Python service classes | Modular and testable business logic |
| SQLite | Local persistence without a database server |
| Google Gemini | AI-assisted service classification |
| Deterministic fallback | Continued operation during AI failures |
| Centralized authorization | Consistent permission checks |
| Human review | Preservation of employee authority |
| Audit records | Recommendation and decision traceability |

## Architectural Alternatives

The earlier design considered a client-only application,
microservices, and a modular web application.

A modular web application was selected because it provides
clear component boundaries without introducing unnecessary
deployment complexity.

## Changes from Assignment 2

The original architecture proposed a separate REST API.

The final prototype uses direct Python service calls instead
of a separately deployed API while retaining logical
separation between presentation, application services,
AI integration, and persistence.

Production authentication was replaced with simulated
identities and backend role checks.

A separate administrator interface was not implemented.

Routing decisions are recorded rather than dispatched to
real employees or external retail systems.

The prototype does not implement concurrent-user conflict
resolution or production-grade availability monitoring.

## Deployment Architecture

QueueAssist runs locally through Streamlit.

The application requires a Python environment and its
documented dependencies.

Live AI classification requires a configured Gemini API key
and network access.

The application can operate with deterministic classification
fallback when Gemini is unavailable.

## Known Limitations

- Single-user local prototype.
- Simulated authentication.
- No separate REST API deployment.
- No production administrator interface.
- No real retail system integration.
- No actual employee dispatch integration.
- No validated concurrent-user operation.
- No verified response-time or availability guarantees.
- Sensitive input detection is not comprehensive.
- External AI availability is not guaranteed.
- Audit logging is not a tamper-proof production audit system.

## Related Documentation

- [Requirements](requirements.md)
- [Design Reference](design_reference.md)
- [Validation Results](validation.md)
- [AI Assistance Log](ai_assistance_log.md)
- [Demonstration Walkthrough](demo_walkthrough.md)
