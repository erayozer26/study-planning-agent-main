# Testing and evaluation

## Reproduce the results

Run from the root of the local project. On systems where `python` resolves to Python 3, it can replace `python3`.

```bash
git status
python3 -m unittest discover -s tests -v
python3 run.py --reset-db
python3 run.py --reset-db --overbooked
python3 inspect_database.py
python3 run.py --reset-db --no-assignments
python3 run.py --reset-db --calendar-fail
python3 -m agent.reflection_demo
```

The supplied Week 11 baseline passed **13 of 13** tests. The sprint branch passed **18 of 18**, including all 13 originals and five new CLI and SQLite tests. Each new test uses an independent temporary database.

## Observed scenario results

| Scenario | Final user-facing outcome | Reflection ran | Persisted evidence | Matches expected behavior |
| --- | --- | --- | --- | --- |
| Normal | `APPROVED` with Monday and Tuesday sessions | Yes, accepted | One plan, two items in distinct slots, and a request-linked acceptance event | Yes |
| Overbooked | `NOT APPROVED: duplicate calendar slot detected`. No schedule lines. | Yes, rejected | Three assignments, two calendar slots, a request-linked rejection event and zero plan rows | Yes |
| Missing input | `Please enter at least one assignment.` The final state is `WaitingForInput`. | No | The request is `WaitingForInput`. No tool calls or plan rows. | Yes |
| Calendar failure | `Could not generate plan: Calendar service unavailable`. The final state is `Failed`. | No | A `Failed` request and tool call with status `FAILED` and details `Calendar service unavailable`. Zero plan rows. | Yes |
| Invalid reflection demo | `REJECTED` with missing assignment `[202]` and a session that violates policy | Yes, rejected | The standalone reviewer demo runs in memory. | Yes |

## SQLite evidence

Selected lines from the inspector run immediately after the overbooked case:

```text
assignments: 3
study_plans: 0
plan_items: 0
LATEST REQUEST -> id=1 state=Completed
MEMORY -> request=1 Reflection rejected the generated study plan: duplicate calendar slot detected
```

The request reached the end of generation. The linked event records rejection, and the empty plan tables confirm that the candidate did not become a stored schedule. The other scenarios were run after capturing this trace because each reset replaces the demo database.

## Metrics

- **Task success across the evaluation suite: 1/5 (20%).** The numerator counts scenarios that actually produced a usable plan. Only the normal scenario produced one. Among scenarios with valid input and sufficient availability, the result was **1/1**.
- **Controlled-behavior correctness: 5/5 (100%).** The numerator counts scenarios that matched their expected behavior. Appropriate rejections, missing-input handling and the controlled calendar failure therefore count toward correctness.
