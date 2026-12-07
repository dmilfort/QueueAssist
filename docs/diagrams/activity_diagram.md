# QueueAssist Activity Diagram

## Customer Service Workflow

```mermaid
flowchart TD
    A([Start]) --> B[Enter customer details]
    B --> C{Valid synthetic input?}

    C -->|No| D[Reject input]
    D --> B

    C -->|Yes| E[Create waiting ticket]
    E --> F[Generate classification]
    F --> G{Employee review}

    G -->|Accept| H[Apply suggested category]
    G -->|Correct| I[Apply employee category]
    G -->|Reject| J[Record rejection]
    J --> F

    H --> K[Generate routing recommendation]
    I --> K

    K --> L{Employee routing decision}
    L -->|Accept| M[Record suggested assignment]
    L -->|Override| N[Record alternative assignment]
    L -->|Reject| O[Record rejection]
    O --> K

    M --> P[Begin customer assistance]
    N --> P

    P --> Q{Escalation required?}

    Q -->|Yes| R[Escalate ticket]
    R --> S[Supervisor review]
    S --> T{Resolution}
    T -->|Return to queue| U[Waiting]
    T -->|Resume assistance| P
    U --> P

    Q -->|No| V[Complete service]
    V --> W[Move ticket to history]
    W --> X([End])
```

## Workflow Controls

- Invalid or potentially sensitive input is rejected.
- AI classifications require employee review before routing.
- Employees may accept, correct, or reject recommendations.
- Routing assignments remain advisory until reviewed.
- Escalation resolution requires supervisor authorization.
- Completed tickets remain available in customer history.
- Significant actions are recorded in the audit trail.

## Scope

The diagram represents the recommended operational workflow.

The prototype permits authorized employees to update customer
statuses independently of classification and routing approval.
Therefore, the diagram is not a strict representation of every
possible backend state transition.
```
