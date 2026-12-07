# QueueAssist — AI Assistance Log

## Purpose

This document will the use of generative AI throughout
the development of QueueAssist, including generated
suggestions, developer decisions, validation, and revisions.

## Entry 1 — Project Planning and Setup

### AI Assistance

AIs including ChatGPT and Claude assisted in the final project instructions, planning the development stages, selecting the technology stack, and organizing the repository.

### Developer Decisions
The developer chose to continue the QueueAssist project
from Assignments 1 and 2 and develop a functional prototype
using Python and Streamlit.

### Validation
- Created the project directory.
- Opened the project in Visual Studio Code.
- Created a Python virtual environment.
- Installed the required dependencies.
- Initialized the Git repository.

### Issues and Resolutions
- An existing file prevented the creation of a directory
  named QueueAssist. The new project directory was named
  QueueAssist-Final instead.
- The VS Code command-line shortcut was unavailable.
  The project folder was opened manually.

### Limitations
Application functionality has not yet been implemented
or tested.


## Entry 2 — Core Logic and Database Implementation

### AI Assistance

AIs including ChatGPT and Claude assisted in the final project instructions, planning the development stages, selecting the technology stack, and organizing the repository.

### Design Decisions

- Preserve employee authority over service decisions.
- Use first-come, first-served routing as the default.
- Require human review for ambiguous classifications.
- Use SQLite for lightweight persistent storage.
- Use parameterized SQL queries and foreign key constraints.
- Save related database records within transactions.
- Use temporary databases during automated testing.

### Validation

- Core queue management tests were executed.
- Database tests were prepared to verify persistence,
  record integrity, and transaction rollback.
- Manual persistence verification was planned.

### Limitations

- The prototype currently uses rule-based classification.
- Gemini integration has not yet been implemented.
- Employee identities are simulated.
- Full authorization controls remain to be implemented.
- Concurrent multi-user database access is not supported.
- Recovery of in-memory state after a database write
  failure requires further implementation.


## Entry 3 — Gemini AI Integration

### AI Assistance

AIs including ChatGPT and Claude assisted in the final project instructions, planning the development stages, selecting the technology stack, and organizing the repository.

### Design Decisions

- Restrict Gemini to approved service categories.
- Treat customer visit reasons as untrusted input.
- Validate AI-generated JSON responses.
- Preserve employee authority over classifications.
- Fall back to deterministic rules when Gemini fails.
- Block recognizable sensitive information.
- Keep API credentials outside the source repository.
- Use mocked responses for reproducible automated tests.

### Validation

- Automated AI integration tests were prepared.
- Live Gemini classification verification was planned.
- Ambiguous request handling was included in testing.

### Limitations

- AI classification may be inaccurate.
- Prompt injection safeguards are not foolproof.
- Pattern-based sensitive data screening is incomplete.
- Gemini availability depends on an external service.
- The response-time requirement has not yet been
  fully evaluated.
- Employee review remains necessary.


### Debugging and Revisions

During live Gemini integration testing, the following
issues were identified and resolved:

- The original Gemini model alias was unavailable.
- Gemini 2.5 Flash was unavailable to new users.
- The model was changed to gemini-3.5-flash-lite.
- The original four-second timeout violated Gemini's
  minimum deadline requirement of ten seconds.
- The timeout was increased to thirty seconds.

### Validation Results

- 55 automated tests passed in 1.56 seconds before
  the timeout adjustment.
- Rule-based fallback successfully handled API failures.
- Live Gemini classification was successfully verified
  using the AI-GEMINI-01 source identifier.

### Remaining Limitations

- Gemini depends on external API availability.
- The five-second response-time requirement has not
  yet been verified.
- AI recommendations still require employee review.


## Entry 4 — Streamlit User Interface

### AI Assistance

AIs including ChatGPT and Claude assisted in the final project instructions, planning the development stages, selecting the technology stack, and organizing the repository.

### Implementation

- Employee dashboard and queue statistics.
- Customer check-in form.
- AI classification display and review controls.
- Deterministic service routing recommendations.
- Customer status management.
- Completed customer history.
- Audit trail visualization.
- Custom dark application theme.

### Debugging and Revisions

The routing recommendation display was revised
to remove an immediate application rerun and
provide direct feedback to the employee.

### Validation

- The Streamlit application launched successfully.
- The user confirmed the application was working.
- Routing rule R-03 correctly recommended a
  Sales Associate for a Device Upgrade.
- Routing explanations and human oversight
  warnings were displayed successfully.

### Limitations

- Employee identity is currently simulated.
- Role-based authorization is not yet implemented.
- Routing acceptance and override decisions
  require additional implementation.
- Concurrent employee sessions are not supported.
- Formal performance validation remains pending.

## Entry 5 — Security and Human Oversight

### Objective

Strengthen QueueAssist by implementing role-based authorization, employee oversight, routing review controls, and supervisor escalation management.

### AI Assistance

AI assisted with:

- Designing employee, supervisor, and viewer permissions.
- Implementing a centralized security service.
- Extending the existing queue service with backend authorization.
- Implementing routing acceptance, rejection, and overrides.
- Preventing outdated routing recommendations from being approved.
- Restricting escalation resolution to supervisors.
- Integrating security controls into the Streamlit interface.
- Developing 39 additional automated tests.

### Human Review and Revisions

The implementation was divided into smaller stages to reduce the risk of introducing errors into the existing application.

Inheritance was used to preserve the original queue service while extending its functionality with authorization controls.

The developer requested simpler code comments without decorative separators. The Streamlit implementation was revised accordingly.

The developer executed the automated tests locally and confirmed that all 94 tests passed. The updated Streamlit application was also launched and confirmed to work as intended.

### Validation Results

- Security permission tests: 17 passed.
- Secure queue service tests: 22 passed.
- Total automated tests: 94 passed.
- Updated Streamlit interface: successfully launched and manually reviewed.

### Limitations

- User identities are simulated rather than authenticated.
- The application is designed as a single-user educational prototype.
- Routing decisions are recorded but do not dispatch actual employees.
- Authorization failures without a valid customer ticket cannot be reliably persisted.
- The application must only be used with synthetic customer information.

### Human Authority

AI-generated classifications and rule-based routing recommendations remain advisory. Employees retain authority over classification and routing decisions, while supervisors are responsible for resolving escalated tickets.

## Entry 6 — Comprehensive Automated Validation

### Objective

Evaluate QueueAssist's backend reliability through expanded workflow testing and measurable code coverage analysis.

### AI Assistance

AI assisted with:

- Selecting pytest-cov for statement coverage measurement.
- Designing 12 additional end-to-end workflow tests.
- Creating simulated AI failure scenarios.
- Testing database persistence across service restarts.
- Evaluating authorization and human oversight throughout complete workflows.
- Interpreting the generated coverage report.
- Documenting validation results and limitations.

### Human Review and Revisions

The developer installed the coverage testing dependency, implemented the workflow tests, executed the test suite locally, and generated an HTML coverage report.

The developer provided a screenshot of the coverage results for review.

A decision was made to prioritize meaningful functional testing rather than pursuing 100% statement coverage solely as a numerical objective.

### Validation Results

- Backend statement coverage: 95%.
- Initial coverage target: 90%.
- Total executable statements: 522.
- Covered statements: 495.
- Uncovered statements: 27.
- Excluded statements: 0.

### Limitations

The coverage results do not establish complete correctness, production-grade security, live AI reliability, or frontend test coverage.

Mocked AI responses were used for reproducible automated testing. Live AI behavior requires separate manual validation.


## Entry 7 — Architecture and Project Documentation

### Objective

Prepare clear architecture diagrams, requirements traceability,
installation instructions, and repository documentation for
the final project submission.

### AI Assistance

ChatGPT and Claude assisted with:

- Creating the system architecture diagram.
- Creating the UML class diagram.
- Creating the sequence diagram.
- Creating the activity diagram.
- Refining Mermaid diagram syntax.
- Documenting architectural decisions.
- Preparing the project README.
- Mapping functional requirements to implementation and tests.
- Preparing contribution and development guidelines.

### Human Review and Revisions

encountered Mermaid syntax errors while
preparing the architecture diagrams.

The diagram code was revised to improve compatibility.
The developer subsequently rendered and exported the diagrams
as SVG files and added them to the project repository.

The documentation was prepared to distinguish implemented
functionality from production capabilities that remain
outside the prototype scope.

### Limitations

The architecture diagrams simplify selected internal
implementation details for readability.

Formal performance guarantees, production authentication,
and concurrent-user operation have not been validated.

Documentation and diagrams should be reviewed against
the final source code before submission.
