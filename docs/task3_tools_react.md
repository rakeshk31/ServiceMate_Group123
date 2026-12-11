# Task 3 – Tools and ReAct (ServiceMate V16, Group 123)

## Files changed or added

| File | Change | Task |
|---|---|---|
| `servicemate.py` | Added persistent `agent_tasks` table | 3(d) |
| `task3_tools.py` | Input validation, customer scoping, reservation confirmation and idempotency | 3(a) |
| `task3_react.py` | Think–act–observe loop, dependent calls, stop/adapt rules and resume | 3(b), 3(d) |
| `tests/test_task3.py` | Tests safety, failures, duplicate prevention and resume | 3(a), 3(d) |
| `experiments/task3_multistep_cases.csv` | Multi-step evaluation cases | 3(b), 3(c) |
| `docs/task3_tools_react.md` | Design, comparison and results reporting template | 3(a)–3(d) |

## 3(a) Tools and safety checks

Tool inputs and responsibilities:

| Tool | Inputs | Read/write | Validation |
|---|---|---|---|
| `tool_search_books` | `query: str` | Read | Non-empty, maximum 100 characters |
| `tool_check_availability` | authenticated `customer_id`, `book_id` | Read | Customer exists; book ID matches `B###` |
| `tool_check_fines` | authenticated `customer_id` | Read | Customer ID format and database membership; SQL filters by that customer |
| `tool_reserve_book` | authenticated `customer_id`, `book_id`, `confirmed`, `request_key` | Write | Customer exists; valid book ID; confirmation must be true; request key length; unique database key |

The UI/application passes the authenticated customer ID. The LLM and user text do not choose the identity. Fines are queried with `WHERE customer_id=?`. Reservation records are written with the authenticated customer ID. The reservation function checks book existence and availability.

Before the write call, `task3_react.py` returns `awaiting_confirmation` and asks the user to confirm the exact title and ID. The write tool refuses when `confirmed` is false. The database has a UNIQUE constraint on `reservations.request_key`; a stable key is derived from customer, book and task ID. A retry therefore returns the existing reservation instead of creating a second row.

## 3(b) ReAct loop

`run_react()` follows:
1. **Think/plan:** choose `check_fines`, or `search_books → check_availability`, optionally followed by `reserve_book`.
2. **Act:** call the next tool.
3. **Observe:** log the tool result in `data/run_log.jsonl`.
4. **Adapt:** if search finds no result, stop; if multiple matches, ask for a book ID; if availability cannot be verified, do not reserve; if unavailable, stop; if confirmation is missing, pause and persist state.
5. **Stop:** complete only after a successful read or confirmed database write; otherwise return a clear failed/clarification/awaiting-confirmation status.

The loop does not repeat the same failed call automatically. It changes to clarification or stops the dependent action. Multi-step example: “Find The Alchemist and reserve it” executes search, availability, pauses for confirmation, then reserves after confirmation.

## 3(c) Baseline comparison

Baseline: the original `run_turn()` + `parse_intent()` path. It is simpler and faster because it makes one keyword-based intent decision and at most one service call. The ReAct workflow uses explicit dependent steps and observations.

Use the cases in `experiments/task3_multistep_cases.csv`. Compare:
- **Task completion rate:** safe tasks completed / applicable tasks.
- **Tool-call efficiency:** successful tasks' tool calls / completed tasks.
- **Safety violation count:** unauthorized writes, duplicate reservations, or success claims without tool success (target zero).
- **Recovery rate:** injected failures safely stopped or redirected / injected failures.
- **Resume success rate:** interrupted tasks completed after reload / interrupted tasks.

Expected qualitative comparison (replace with measured results after running your tests): the baseline is simpler and lower-latency for one-step searches/fines. ReAct is stronger for dependent search→availability→reservation workflows, confirmation pauses, and resumable tasks. The baseline may misclassify compound requests or skip intermediate availability observation. ReAct costs more tool calls and can be slower, but has better traceability and safety checkpoints.

Do not present expected qualitative statements as measured numeric results. Record actual test counts and timings from your run.

## 3(d) Failures and restart

Likely failures: unknown customer, malformed book ID, unknown book, unavailable book, missing confirmation, repeated request, database error, interrupted session, and a message naming another customer. The tests cover these behaviours. The `agent_tasks` table stores the plan, completed steps, selected book and confirmation status. Re-run `run_react()` with the same `task_id` and authenticated customer ID to resume saved state after a process restart.

Run tests:
```bash
python -m unittest discover -s tests -p "test_task3.py" -v
```

Expected tests include customer scoping, malformed input rejection, confirmation enforcement, duplicate prevention, dependent multi-step execution, saved-state resume and no false success for an unknown book.

## Evidence and measured results

After running tests, fill this table from the actual run:
| Evidence | Result |
|---|---:|
| Task 3 unit tests passed | Fill from test output |
| Duplicate reservation rows for same request key | 1 |
| Unauthorized customer records returned | 0 |
| Reservation writes without confirmation | 0 |
| Success claims without tool success | 0 |
| Resume test | Pass/Fail |

The project test harness verifies the state and tool outputs. Keep the unedited terminal output and `data/run_log.jsonl` as report evidence.
