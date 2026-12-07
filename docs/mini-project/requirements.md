# Safe scheduling requirements

## User story

As a student, I want the study-planning agent to warn me when it cannot produce a conflict-free schedule, so that I do not follow a misleading or overlapping plan.

## Acceptance criteria and traceability

New tests are in [test_safe_scheduling.py](../../tests/test_safe_scheduling.py). Run both the Week 11 and mini-project tests with `python3 -m unittest discover -s tests -v`.

| ID | Observable requirement | Implementation | Automated verification |
| --- | --- | --- | --- |
| AC-01 | Two assignments fit in two unique slots. Reflection accepts the plan and the CLI displays both sessions. | `run.py`, `AgentCoordinator.run_reviewed`, `ReflectionAgent.review` | `test_two_assignments_produce_two_distinct_approved_slots` |
| AC-02 | Three assignments and two unique slots trigger a rejection with a reason. The CLI reports `NOT APPROVED` and displays no schedule lines. | `run.py --overbooked`, `ReflectionAgent.review`, `AgentCoordinator.run_reviewed` | `test_overbooked_schedule_reports_rejection_without_plan_lines` |
| AC-03 | SQLite retains the rejection reason on the corresponding request. The rejected candidate produces zero saved plan rows. | `AgentCoordinator.run_reviewed`, `SQLiteMemoryStore.append` | `test_rejection_persists_on_the_request_without_saving_candidate` |
| AC-04 | Missing assignments lead to `WaitingForInput`. Calendar invocation and reflection are skipped. | `StudyPlanningOrchestrator._generate`, `AgentCoordinator.run_reviewed` | `test_missing_input_skips_calendar_and_review` and the Week 11 waiting test |
| AC-05 | A calendar outage leads to `Failed` with a persisted tool failure and no approved schedule. | `StudyPlanningOrchestrator._generate`, `AgentCoordinator.run_reviewed` | `test_calendar_failure_keeps_the_tool_trace_and_skips_review` and the Week 11 failure test |
| AC-06 | The Week 11 suite and at least three new tests pass, including the overbooked case. | Existing suite plus the five new tests | `python3 -m unittest discover -s tests -v` |

## Design assumptions

- A study session occupies one of the distinct slots supplied by the existing fake calendar. Reflection checks repeated slot labels under this slot model.
- `Completed` describes candidate generation. Reflection supplies the review verdict, and only an accepted candidate becomes the coordinated result's approved plan.
- The command-line demo uses fixed calendar availability. After a conflict, a retry needs enough distinct slots from the calendar provider. The agent performs no automatic repair.
