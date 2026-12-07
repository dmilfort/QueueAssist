# QueueAssist

## AI-Assisted Customer Queue and Priority Assistant

QueueAssist is an AI-assisted retail customer service management
application developed for the CEN4010 Software Engineering
final project.

The application helps retail employees organize customer queues,
classify service requests, generate routing recommendations,
and manage customer service workflows while maintaining
human oversight and decision-making authority.

## Problem Statement

Retail employees frequently manage multiple customers with
different service needs. Manually identifying customer requests,
organizing queues, and determining appropriate service assignments
can create inefficiencies and inconsistent customer experiences.

QueueAssist addresses this problem by combining AI-assisted
classification, deterministic business rules, and employee
review within a centralized customer management interface.

## Features

- Synthetic customer check-in
- AI-assisted service classification using Google Gemini
- Deterministic classification fallback
- First-in, first-out queue recommendations
- Rule-based service routing
- Employee classification corrections
- Routing acceptance, rejection, and overrides
- Customer status management
- Supervisor escalation resolution
- Role-based authorization
- Read-only viewer access
- Persistent customer history
- Audit logging and decision traceability
- Sensitive input detection

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive user interface |
| Google Gemini | AI-assisted classification |
| SQLite | Persistent data storage |
| pytest | Automated testing |
| pytest-cov | Code coverage analysis |
| python-dotenv | Environment configuration |
| Mermaid | Architecture and UML diagrams |
| Git | Version control |

## System Architecture

![QueueAssist System Architecture](docs/diagrams/system_architecture.svg)

QueueAssist uses a modular architecture that separates
presentation, authorization, business logic, AI integration,
deterministic rules, audit logging, and persistent storage.

Additional architecture documentation is available in
[docs/architecture.md](docs/architecture.md).

## Installation

### Prerequisites

- Python 3.10 or later
- Git
- A Google Gemini API key for live AI functionality

### Create a Virtual Environment

From the project root directory, run:

```bash
python3 -m venv .venv
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Configure Environment Variables

Create a local environment configuration file:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure the following variables in the .env file:

```text
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
DATABASE_PATH=data/queueassist.db
```

The Gemini API key is optional for rule-based operation.
If AI processing is unavailable, QueueAssist uses
deterministic fallback classification.

Never commit the private .env file to version control.

## Running the Application

```bash
python -m streamlit run app.py
```

Open the following address in a web browser:

http://localhost:8501

## Demo Roles

| Role | Permissions |
|---|---|
| Employee | Customer check-in, classification review, routing review, status updates, and escalation |
| Supervisor | Employee permissions, escalation resolution, and audit access |
| Viewer | Read-only access to customer queues and history |

Demo identities simulate authorization for educational
purposes and do not represent production authentication.

## Application Workflow

1. Select a demo identity.
2. Check in a fictional customer.
3. Generate an AI-assisted classification.
4. Accept, correct, or reject the classification.
5. Generate a routing recommendation.
6. Accept, override, or reject the suggested assignment.
7. Update the customer's service status.
8. Escalate the ticket if supervisor assistance is required.
9. Complete the ticket and review customer history.

See the [Demonstration Walkthrough](docs/demo_walkthrough.md)
for detailed demonstration scenarios.

## Automated Testing

Run the automated test suite:

```bash
python -m pytest -v
```

Run backend coverage analysis:

```bash
python -m pytest --cov=src --cov-report=term-missing
```

Generate an HTML coverage report:

```bash
python -m pytest --cov=src --cov-report=html
```

## Validation Results

| Metric | Result |
|---|---|
| Automated test suite | 106 tests |
| Backend statement coverage | 95% |
| Executable backend statements | 522 |
| Covered statements | 495 |
| Uncovered statements | 27 |

Validation includes unit tests, integration tests,
complete workflow tests, authorization tests, database
persistence tests, and simulated AI failure scenarios.

Additional results are available in
[docs/validation.md](docs/validation.md).

## Project Structure

```text
QueueAssist-Final/
    app.py
    requirements.txt
    README.md
    CONTRIBUTING.md
    LICENSE
    .env.example
    .gitignore
    .streamlit/
        config.toml
    src/
        __init__.py
        models.py
        queue_service.py
        secure_queue_service.py
        security.py
        ai_agent.py
        database.py
        rules.py
        audit.py
    tests/
        test_queue.py
        test_rules.py
        test_database.py
        test_ai_agent.py
        test_security.py
        test_secure_queue_service.py
        test_workflows.py
    data/
        sample_customers.json
    docs/
        requirements.md
        architecture.md
        design_reference.md
        validation.md
        ai_assistance_log.md
        demo_walkthrough.md
        diagrams/
        evidence/
```

## Security and Privacy

QueueAssist is an educational prototype intended exclusively
for synthetic customer information.

The application includes:

- Backend role-based permission checks
- Sensitive input detection
- Supported AI output validation
- Human approval of recommendations
- Supervisor-only escalation resolution
- Audit records for significant system actions
- Environment-based API key configuration

These controls demonstrate security principles but do not
constitute production-grade security or privacy protection.

## Human Oversight

AI-generated classifications and deterministic routing
recommendations are advisory.

Employees retain final authority over classification and
routing decisions. Supervisors retain authority over
escalation resolution.

The AI agent cannot independently complete customer tickets
or dispatch employees.

## Documentation

- [Requirements](docs/requirements.md)
- [Solution Architecture](docs/architecture.md)
- [Design Reference](docs/design_reference.md)
- [System Architecture Diagram](docs/diagrams/system_architecture.md)
- [UML Class Diagram](docs/diagrams/class_diagram.md)
- [Sequence Diagram](docs/diagrams/sequence_diagram.md)
- [Activity Diagram](docs/diagrams/activity_diagram.md)
- [Validation Results](docs/validation.md)
- [AI Assistance Log](docs/ai_assistance_log.md)
- [Demonstration Walkthrough](docs/demo_walkthrough.md)
- [Contribution Guidelines](CONTRIBUTING.md)

## Known Limitations

- Simulated identities instead of production authentication
- Single-user local prototype
- External AI availability is not guaranteed
- No integration with real retail customer accounts
- No actual employee dispatch integration
- No validated concurrent-user performance
- Sensitive input detection is not comprehensive
- Backend coverage does not measure frontend coverage

## AI Assistance Disclosure

ChatGPT was used throughout the development process to assist
with architecture planning, implementation, debugging,
automated testing, documentation, and design refinement.

AI-generated suggestions were reviewed, implemented,
and tested locally by the developer.

See the [AI Assistance Log](docs/ai_assistance_log.md)
for additional information.

## Author

Destiny Milfort

CEN4010 - Software Engineering

Fall 2026

## License

See the [LICENSE](LICENSE) file for licensing information.
