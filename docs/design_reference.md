# QueueAssist — Project Reference

## About This Project

QueueAssist is an AI-assisted customer queue and service
prioritization system designed for retail environments.

The application helps employees manage customer arrivals,
classify service requests, recommend routing options,
and maintain an organized customer queue.

## Technology Stack

- Python
- Streamlit
- SQLite
- Google Gemini API
- Pytest
- Git and GitHub

## Project Scope

The prototype will support:

- Customer check-in using synthetic data.
- AI-assisted service classification.
- Customer queue management.
- Service routing recommendations.
- Employee approval, correction, and overrides.
- Customer status updates.
- Supervisor escalation.
- Recommendation explanations.
- Audit logging.
- Manual fallback when AI is unavailable.

## Out of Scope

- Real customer accounts.
- Payment processing.
- Real customer personal information.
- Integration with existing retail systems.
- Autonomous AI-controlled service decisions.

## Behavioral Instructions

When assisting with QueueAssist:

1. Follow the established project requirements and architecture.
2. Keep the code modular, readable, and maintainable.
3. Avoid unnecessary complexity and unrelated features.
4. Use synthetic customer information exclusively.
5. Never hardcode API keys or credentials.
6. Validate AI-generated recommendations before displaying them.
7. Preserve employee authority over final service decisions.
8. Handle missing information and AI failures gracefully.
9. Provide automated tests for important functionality.
10. Document implementation decisions and known limitations.
11. Do not claim successful validation without test evidence.
12. Explain significant code changes before implementation.

## Development Approach

Implement the application in small, testable iterations.
Review and validate AI-generated code before accepting it.
Maintain traceability between requirements, implementation,
and validation evidence.

# QueueAssist Design Reference

## Project Information

- Project: QueueAssist
- Author: Destiny Milfort
- Course: CEN4010 - Software Engineering
- Semester: Fall 2026
- Project Type: AI-enabled software prototype

## About This Project

QueueAssist is an AI-assisted customer queue and priority
management application designed for retail service environments.

Retail employees frequently manage multiple customers with
different service needs while balancing existing service
responsibilities.

QueueAssist centralizes customer check-in information, provides
service classification recommendations, supports queue management,
and assists employees with routing decisions.

The application supports employee judgment rather than replacing it.

## Problem Scenario

When customer arrivals exceed available employees, retail staff
must track arrival order, remember customer requests, identify
appropriate service assignments, and recognize situations that
require supervisor assistance.

This can result in inconsistent queue organization, communication
difficulties, and inefficient service coordination.

QueueAssist provides a centralized interface for managing these
responsibilities.

The problem scenario is based on familiarity with customer-facing
retail workflows. No formal stakeholder interview or measured
business improvement is claimed.

## Project Objectives

- Improve customer queue visibility.
- Organize customer service requests.
- Provide AI-assisted service classifications.
- Support consistent routing recommendations.
- Preserve employee decision-making authority.
- Support supervisor escalation.
- Maintain traceable recommendation and decision records.
- Demonstrate responsible AI integration.

## Project Scope

### Included

- Synthetic customer check-in
- Active customer queue
- AI-assisted service classification
- Deterministic classification fallback
- Employee classification review
- Rule-based routing recommendations
- Employee routing overrides
- First-in, first-out queue recommendations
- Customer status management
- Supervisor escalation
- Role-based authorization
- SQLite persistence
- Customer history
- Audit logging

### Excluded

- Real customer information
- Payment processing
- Financial transactions
- Real customer account access
- Integration with retail company systems
- Automatic AI-controlled employee dispatch
- Production authentication
- Multi-store deployment
- Concurrent-user operation

## Stakeholders

| Stakeholder | Responsibility |
|---|---|
| Customer | Communicates the reason for visiting |
| Employee | Creates tickets, reviews recommendations, and manages service |
| Supervisor | Resolves escalations and reviews audit records |
| Viewer | Observes queue information without modification permissions |
| Developer | Maintains application logic and approved rules |
| AI component | Produces candidate service classifications |

The original design also identified a system administrator.
A separate administrator interface is not implemented in the
bounded prototype.

## Approved Service Categories

- General Inquiry
- Purchase
- Device Upgrade
- Activation
- Account Assistance
- Troubleshooting
- Return or Exchange
- Device Setup
- Needs Review

Needs Review represents an unresolved classification requiring
employee attention.

## Customer Statuses

| Status | Description |
|---|---|
| Waiting | Customer is waiting for assistance |
| Being Assisted | Customer is currently receiving assistance |
| Escalated | Customer requires supervisor review |
| Completed | Customer service has concluded |

## Allowed Status Transitions

| Current Status | Allowed Next Status |
|---|---|
| Waiting | Being Assisted, Escalated |
| Being Assisted | Waiting, Escalated, Completed |
| Escalated | Waiting, Being Assisted |
| Completed | None |

Escalation resolution requires supervisor authorization.

## Recommendation Review States

- Pending Review
- Accepted
- Corrected
- Overridden
- Rejected

AI classifications remain pending until an authorized employee
reviews them.

Routing recommendations are generated from deterministic rules
and remain advisory until reviewed.

## Approved Routing Rules

| Rule | Category | Suggested Assignment |
|---|---|---|
| R-01 | General Inquiry | Available Associate |
| R-02 | Purchase | Sales Associate |
| R-03 | Device Upgrade | Sales Associate |
| R-04 | Activation | Activation Specialist |
| R-05 | Account Assistance | Account Support |
| R-06 | Troubleshooting | Technical Support |
| R-07 | Return or Exchange | Returns Support |
| R-08 | Device Setup | Device Support |
| R-09 | Needs Review | Employee Review Required |
| R-10 | Next customer | Earliest waiting customer |

These are fictional prototype rules and do not represent
official policies of any retail company.

## AI Operating Boundaries

The AI component may:

- Analyze synthetic customer visit reasons.
- Recommend an approved service category.
- Provide a brief classification explanation.
- Return an unresolved classification for human review.

The AI component must not:

- Invent unsupported service categories.
- Automatically change customer status.
- Automatically approve recommendations.
- Determine final employee assignments.
- Access real customer accounts.
- Process financial transactions.
- Receive intentionally supplied sensitive customer information.
- Modify approved business rules.

## Human Oversight

Employees retain authority over classification and routing
recommendations.

An employee may accept, correct, override, or reject a
recommendation where appropriate.

Supervisors retain authority over escalation resolution.

The system records significant actions and decisions for
traceability.

## Security and Privacy

QueueAssist uses synthetic customer information exclusively.

The application demonstrates backend permission checks,
sensitive input detection, AI output validation, and
environment-based credential management.

These controls are educational safeguards and are not
production-grade security guarantees.

## Behavioral Instructions for AI-Assisted Development

When assisting with QueueAssist development:

- Remain within the established project scope.
- Preserve existing functional and nonfunctional requirements.
- Follow the modular Python architecture.
- Avoid unnecessary dependencies and complexity.
- Use readable code and concise comments.
- Provide complete replacement files when substantial changes
  are required.
- Preserve centralized authorization checks.
- Maintain human authority over AI recommendations.
- Use synthetic examples and test data.
- Never expose API keys or private configuration.
- Include relevant tests when modifying functionality.
- Explain significant design decisions and limitations.
- Distinguish verified results from expected outcomes.
- Distinguish required deliverables from optional improvements.
- Document significant AI contributions and human revisions.

## Definition of Success

A successful prototype demonstrates a complete synthetic
customer service workflow, including check-in, classification,
human review, routing, status management, escalation, and
completion.

The prototype must demonstrate authorization, persistence,
AI fallback behavior, and traceable human decisions.

Success does not imply production readiness or verified
business performance improvements.
