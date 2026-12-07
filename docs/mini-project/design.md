# Review before saving a plan

The Week 11 planner cycles through calendar slots. With three assignments and two slots, it builds a candidate that uses the first slot twice. Week 11 reflection already detects that duplicate. This sprint makes its verdict control whether the candidate becomes a saved plan.

The coordinated workflow generates an in-memory candidate and returns its request ID and generation state to the coordinator. The coordinator asks ReflectionAgent to check assignment coverage, session length and slot uniqueness. On rejection it writes the reasons to SQLite memory under that request ID and returns a result with an empty approved-plan field. The CLI prints the verdict and reasons. The candidate then goes out of scope, leaving no rows in `study_plans` or `plan_items`. On acceptance, the coordinator asks PlanningAgent to save the plan and records an acceptance event before the CLI displays the sessions.

The SQLite request may show `Completed` beside a rejection event. Generation succeeded, and the request-linked review event records the separate decision. Missing input and calendar failure exit before review. Existing Week 11 callers can still use the direct generation API, and `AgentCoordinator.run` preserves its StudyPlan return type.

| File | Role |
| --- | --- |
| `agent/orchestrator.py` | Returns a request-scoped generation result and allows the coordinated path to defer saving. |
| `agent/planning_agent.py` | Exposes candidate generation and accepted-plan persistence to the coordinator. |
| `agent/coordinator.py` | Routes by generation state, invokes reflection, records the verdict, and returns an approved plan only after acceptance. |
| `run.py` | Adds the third demo assignment and displays the final result. |
| `inspect_database.py` | Displays SQLite memory for the latest request. |
| `tests/test_safe_scheduling.py` | Exercises the CLI and verifies SQLite state independently. |
| `README.md`, `docs/mini-project/` | Document the workflow and verification evidence. |

The existing CalendarPort, factory, logging decorator, PlanningPolicy, ReflectionAgent and SQLite adapters are reused. The demo needs Python's standard library and SQLite. The database schema is unchanged. The conflict check compares discrete slot labels, so a future provider that supplies arbitrary overlapping intervals would need interval-based validation.
