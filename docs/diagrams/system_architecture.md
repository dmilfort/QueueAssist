# QueueAssist System Architecture

## Overview

QueueAssist uses a modular, layered architecture that separates
the user interface, authorization, business logic, AI integration,
deterministic rules, audit logging, and persistent storage.

## Architecture Diagram

```mermaid
flowchart TD
    Employee["Retail Employee"]
    Supervisor["Supervisor"]
    Viewer["Read-Only Viewer"]

    UI["Streamlit User Interface"]
    Secure["Secure Queue Service"]
    Security["Security Service"]
    Queue["Core Queue Service"]
    AI["AI Agent"]
    Gemini["Google Gemini API"]
    Rules["Deterministic Rules"]
    Audit["Audit Service"]
    DB["Database Service"]
    SQLite[("SQLite Database")]

    Employee --> UI
    Supervisor --> UI
    Viewer --> UI

    UI --> Secure
    Secure --> Security
    Secure --> Queue

    Queue --> AI
    AI --> Gemini
    Gemini --> AI
    AI -->|"Fallback"| Rules

    Queue --> Rules
    Queue --> Audit
    Queue --> DB
    DB --> SQLite
```

## Component Responsibilities

| Component | Responsibility |
|---|---|
| Streamlit UI | Customer check-in, queue management, review controls, and history |
| Secure Queue Service | Enforces permissions and human review controls |
| Security Service | Defines demo identities, roles, and permissions |
| Core Queue Service | Manages customer tickets and business logic |
| AI Agent | Generates and validates classification recommendations |
| Google Gemini | External AI classification provider |
| Deterministic Rules | Classification fallback, routing, and FIFO ordering |
| Audit Service | Records system actions and human decisions |
| Database Service | Manages persistent storage operations |
| SQLite | Stores customer tickets, recommendations, decisions, and audit events |

## Architecture Decisions

The prototype uses direct Python service calls instead of
a separately deployed REST API.

SQLite was selected to support lightweight local persistence
without requiring a separate database server.

The AI agent is isolated from final customer status and routing
decisions. Employees retain authority over recommendations.

Role-based authorization is demonstrated using simulated
identities rather than production authentication.
