# QueueAssist Sequence Diagram

## AI-Assisted Customer Service Interaction

```mermaid
sequenceDiagram
    actor E as Employee
    participant UI as Streamlit
    participant S as Secure Queue Service
    participant P as Security Service
    participant Q as Queue Service
    participant AI as AI Agent
    participant G as Gemini
    participant R as Rules
    participant DB as Database

    E->>UI: Enter synthetic customer details
    UI->>S: Check in customer
    S->>P: Verify permission
    P-->>S: Authorized
    S->>Q: Create customer ticket
    Q->>DB: Save ticket and audit event

    UI->>S: Request classification
    S->>P: Verify permission
    S->>Q: Classify customer
    Q->>AI: Process visit reason
    AI->>G: Request classification

    alt Valid AI response
        G-->>AI: Category and explanation
    else API failure or invalid output
        AI->>R: Apply fallback rules
        R-->>AI: Candidate category
    end

    AI-->>Q: Pending recommendation
    Q->>DB: Save recommendation
    Q-->>UI: Display recommendation

    E->>UI: Accept or correct category
    UI->>S: Submit human decision
    S->>P: Verify permission
    S->>Q: Apply reviewed category
    Q->>DB: Save decision and audit event

    E->>UI: Generate routing recommendation
    UI->>S: Request routing
    S->>Q: Generate approved rule suggestion
    Q->>R: Evaluate routing rule
    R-->>Q: Suggested assignment
    Q->>DB: Save recommendation
    Q-->>UI: Display suggested route

    E->>UI: Accept or override route
    UI->>S: Submit routing decision
    S->>P: Verify permission
    S->>DB: Save decision and audit event
    S-->>UI: Confirm human decision
```

## Interpretation

The AI agent generates a candidate classification but cannot
independently approve it.

If Gemini fails or returns unsupported output, deterministic
classification rules provide a fallback recommendation.

Employees review classification and routing recommendations
before accepting or correcting them.

Important actions and human decisions are persisted for
traceability.

This diagram illustrates the normal authorized workflow and
AI failure fallback. Internal calls are simplified for readability.
