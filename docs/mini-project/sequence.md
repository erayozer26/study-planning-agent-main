# Overbooked schedule and rejection

The fake calendar supplies two distinct slots for three assignments. The existing Planner cycles through the slots, so ReflectionAgent sees a duplicate.

```mermaid
sequenceDiagram
    actor Student
    participant CLI as run.py
    participant Coordinator as AgentCoordinator
    participant Planning as PlanningAgent
    participant Reflection as ReflectionAgent
    participant Memory as SQLiteMemoryStore

    Student->>CLI: Run the overbooked scenario
    CLI->>Coordinator: run_reviewed(student, three assignments)
    Coordinator->>Planning: generate_candidate(student, assignments)
    Note over Planning: Fake calendar returns two slots
    Planning-->>Coordinator: Request ID, Completed, candidate with a duplicate slot
    Coordinator->>Reflection: review(assignments, candidate)
    Reflection-->>Coordinator: Rejected with duplicate calendar slot reason
    Coordinator->>Memory: append(rejection reason, request ID)
    Memory-->>Coordinator: SQLite commit completes
    Coordinator-->>CLI: Completed generation, rejected review, no approved plan
    CLI-->>Student: NOT APPROVED and the conflict reason
```
