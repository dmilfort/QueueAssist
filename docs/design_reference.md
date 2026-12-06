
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
