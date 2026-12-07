## Security and Human Oversight Validation

### Automated Testing Results

| Test Module | Tests | Passed |
|---|---:|---:|
| test_queue.py | 16 | 16 |
| test_rules.py | 11 | 11 |
| test_database.py | 13 | 13 |
| test_ai_agent.py | 15 | 15 |
| test_security.py | 17 | 17 |
| test_secure_queue_service.py | 22 | 22 |
| Total | 94 | 94 |

**Overall automated pass rate: 100%**

### Security Controls

The automated test suite validates the following controls:

- Role-based permission enforcement.
- Unauthorized customer check-in prevention.
- Unauthorized recommendation generation prevention.
- Read-only viewer restrictions.
- Employee routing acceptance, rejection, and overrides.
- Invalid routing assignment rejection.
- Duplicate recommendation review prevention.
- Stale routing recommendation invalidation.
- Supervisor-only escalation resolution.
- Restricted audit access.
- Actor identity consistency.
- Authorization denial logging for ticket-linked actions.
- Persistent routing review decisions.

### Manual Interface Validation

The updated Streamlit application was launched locally and confirmed by the developer to operate as intended.

Individual manual test outcomes and supporting screenshots are documented separately as validation evidence.

### Validation Limitations

The tests demonstrate functional correctness within the prototype's defined scope. They do not establish production-grade security, concurrent-user reliability, comprehensive privacy protection, or guaranteed AI response times.

## Comprehensive Automated Validation

### Testing Methodology

QueueAssist was evaluated using unit tests, integration tests, end-to-end workflow tests, and statement coverage analysis through pytest and pytest-cov.

Temporary SQLite databases were used to isolate test data. Mocked Gemini responses were used to simulate AI failures and unsupported outputs without relying on external API availability.

### Backend Coverage Results

| Module | Statements | Missing | Coverage |
|---|---:|---:|---:|
| ai_agent.py | 64 | 7 | 89% |
| audit.py | 12 | 0 | 100% |
| database.py | 63 | 0 | 100% |
| models.py | 67 | 0 | 100% |
| queue_service.py | 137 | 11 | 92% |
| rules.py | 18 | 1 | 94% |
| secure_queue_service.py | 120 | 8 | 93% |
| security.py | 41 | 0 | 100% |
| Total | 522 | 27 | 95% |

### Coverage Evaluation

The backend achieved approximately 95% statement coverage, exceeding the initial coverage target of 90%.

A total of 495 out of 522 executable statements were exercised during automated testing. No statements were explicitly excluded from coverage analysis.

### End-to-End Workflow Scenarios

The expanded test suite includes scenarios for:

- Complete customer check-in through service completion.
- First-in, first-out queue ordering.
- Ambiguous requests and employee corrections.
- Employee routing overrides.
- Supervisor escalation resolution.
- AI service failure and rule-based fallback.
- Unsupported AI output handling.
- Sensitive input protection.
- Completed ticket protection.
- Viewer authorization restrictions.
- Database persistence across service restarts.
- Audit trail traceability.

### Validation Limitations

Statement coverage does not guarantee that every possible execution path has been tested.

The coverage analysis measures backend modules within the src directory and does not include the Streamlit interface.

Mocked AI tests demonstrate controlled failure handling but do not establish live Gemini accuracy, availability, or response-time guarantees.

Production authentication, concurrent-user reliability, and comprehensive privacy protection remain outside the prototype's validated scope.


## Manual Validation Matrix

| ID | Scenario | Expected Result | Actual Result |
|---|---|---|---|
| MV-01 | Customer check-in | Customer ticket appears in active queue | Pending |
| MV-02 | Gemini classification | AI recommends a supported category | Pending |
| MV-03 | Employee classification correction | Employee-selected category is applied | Pending |
| MV-04 | Routing recommendation | Approved routing rule produces a suggestion | Pending |
| MV-05 | Routing override | Employee can select an alternative assignment | Pending |
| MV-06 | Customer completion | Ticket moves from active queue to history | Pending |
| MV-07 | Employee escalation | Ticket status changes to Escalated | Pending |
| MV-08 | Escalation restriction | Employee cannot resolve an escalation | Pending |
| MV-09 | Supervisor resolution | Supervisor can resolve an escalation | Pending |
| MV-10 | Viewer restrictions | Viewer cannot modify customer tickets | Pending |
| MV-11 | Audit traceability | System records actions and actor identities | Pending |
| MV-12 | Application restart | Previously stored tickets remain available | Pending |

### Testing Environment

- Platform: macOS
- Development environment: Visual Studio Code
- Programming language: Python
- User interface: Streamlit
- Database: SQLite
- AI provider: Google Gemini
- Test data: Synthetic customer information

### Validation Scope

Manual validation focuses on representative normal workflows,
exception handling, human oversight, and authorization controls.

Automated validation supplements manual testing through unit,
integration, and workflow tests.

The prototype is not intended for production use. Real authentication,
concurrent-user reliability, comprehensive privacy protection,
and real-world operational improvements remain unvalidated.
