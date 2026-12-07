# QueueAssist Demonstration Walkthrough

## Purpose

Demonstrate QueueAssist's AI-assisted customer queue management,
employee oversight, routing recommendations, and exception handling.

## Launch the Application

Activate the Python virtual environment and run:

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in a web browser.

## Scenario 1: Normal Customer Workflow

1. Select Demo Employee.
2. Open Customer Check-In.
3. Enter Customer 201 as the fictional customer name.
4. Enter "I would like to upgrade my phone" as the visit reason.
5. Confirm that the information is fictional.
6. Submit the check-in.
7. Review the suggested classification.
8. Open Manage Queue and accept or correct the classification.
9. Generate a routing recommendation.
10. Accept the routing recommendation.
11. Change the status to Being Assisted.
12. Change the status to Completed.
13. Verify that the ticket appears in Customer History.

## Scenario 2: Human Oversight

1. Create another synthetic customer ticket.
2. Review the suggested classification.
3. Generate a routing recommendation.
4. Select an alternative approved service assignment.
5. Override the routing recommendation.
6. Verify that the recommendation is marked as Overridden.

## Scenario 3: Exception Handling

1. Select an active customer ticket.
2. Change its status to Escalated.
3. Enter a fictional escalation reason.
4. Verify that Demo Employee cannot resolve the escalation.
5. Switch to Demo Supervisor.
6. Open Supervisor Workspace.
7. Resolve the escalation.
8. Open Audit Trail and inspect the recorded actions.

## Scenario 4: Read-Only Authorization

1. Switch to Demo Viewer.
2. Open Manage Queue.
3. Verify that customer information remains visible.
4. Verify that modification controls are unavailable.
5. Verify that the Audit Trail workspace is unavailable.

## Automated Validation

Run:

```bash
python -m pytest -v --cov=src --cov-report=term-missing
```

## Known Limitations

- Demo identities simulate authorization rather than real authentication.
- Only synthetic customer information should be used.
- Gemini availability depends on external API access.
- Rule-based fallback is available when AI processing fails.
- Routing recommendations do not dispatch actual employees.
- The application is designed as a single-user educational prototype.
