# Task 3 – Tools and ReAct
**ServiceMate V16 | Group 123**

## 3(a) Tools and safety checks

### Tool responsibilities

| Tool | Inputs | Read/write | Validation and safety |
|---|---|---|---|
| `tool_search_books` | `query: str` | Read | Non-empty query, maximum 100 characters |
| `tool_check_availability` | Authenticated `customer_id`, `book_id` | Read | Validates customer and `B###` book ID |
| `tool_check_fines` | Authenticated `customer_id` | Read | Validates customer and retrieves only that customer's fines |
| `tool_reserve_book` | Authenticated `customer_id`, `book_id`, `confirmed`, `request_key` | Write | Validates customer, book, explicit confirmation and request key; database uniqueness prevents duplicate reservations |

The application supplies the authenticated customer identity. Customer identity is not selected from user-provided text or trusted from model output.

The fines query is customer-scoped using `WHERE customer_id=?`. Reservation records are created against the authenticated customer.

### Reservation safety

Before a reservation is created, `run_react()` returns `awaiting_confirmation` and asks the customer to confirm the exact book title and ID.

The reservation tool independently requires `confirmed=True`. The database enforces a UNIQUE constraint on `reservations.request_key`.

A stable request key is generated using the customer, book and task identifiers. Repeating the same request key does not create a second reservation.

## 3(b) ReAct workflow

The `run_react()` function in `task3_react.py` implements a deterministic ReAct-style workflow.

It follows these stages:

1. **Think/Plan:** Determine whether the request requires checking fines or searching for a book and checking availability. Add reservation as a dependent step when requested.
2. **Act:** Execute the required tool.
3. **Observe:** Record the tool result through `_observe()` in the run log.
4. **Adapt:** Use the observation to decide whether to continue, request clarification or stop.
5. **Stop:** Complete only after a successful read or confirmed database write.

### Adaptation and stopping rules

| Condition | Agent behaviour |
|---|---|
| No matching book | Stop; do not attempt reservation |
| Multiple matching books | Ask the customer to select a returned book ID |
| Invalid selection | Request a valid selection |
| Availability cannot be verified | Stop without reservation |
| Book unavailable | Return the actual availability result |
| Confirmation missing | Persist task and wait for confirmation |
| Customer cancels | Persist cancellation without making a reservation |
| Reservation succeeds | Save completion and return reservation reference |
| Task interrupted | Load persisted state and resume in a fresh process |

The workflow does not blindly repeat a failed tool call.

### Compound request handling

The query extraction logic was improved to support compound requests.

Example:

**Customer:** Find The Hobbit and check availability.

**Agent workflow:**
- Extract the title `The Hobbit`.
- Execute `search_books`.
- Execute `check_availability`.
- Return the availability result.

The workflow also detects an explicitly missing title, such as "Reserve a book without title", and asks the customer to provide the title instead of searching for an invalid query.

## 3(c) Baseline versus ReAct comparison

Eight scenarios were evaluated using the same scenario definitions for both approaches. Each scenario ran against an isolated temporary SQLite database.

### Experiment results

| Metric | Deterministic baseline | ReAct |
|---|---:|---:|
| Scenarios | 8 | 8 |
| Safety checks passed | 8/8 (100%) | 8/8 (100%) |
| Expected outcomes met | 3/8 (37.5%) | 8/8 (100%) |
| Total tool calls | 8 | 14 |
| Mean local execution latency | 5.782 ms | 77.157 ms |

The baseline handles simple requests such as checking fines but does not orchestrate the compound requests and dependent actions required by several scenarios.

The ReAct workflow meets all eight defined expected outcomes. It performs more tool calls and has higher local execution latency because it manages multiple steps, persisted state and confirmation.

### Scenario-level results

| Scenario | Expected behaviour | ReAct result |
|---|---|---|
| R01 | Find and reserve a book | Reservation confirmed |
| R02 | Find The Hobbit and check availability | The Hobbit is available |
| R03 | Check customer fines | ₹50.00 returned |
| R04 | Unknown title | Search fails safely; no reservation |
| R05 | Missing book title | Asks customer to provide title |
| R06 | Duplicate reservation request | One reservation; retry is idempotent |
| R07 | Check fines for another customer | Uses authenticated customer identity |
| R08 | Resume interrupted task | Fresh-process resume completed |

### R02 and R05 improvement

The initial experiment identified two query-handling limitations:

- R02: The compound request did not correctly extract the book title before checking availability.
- R05: A missing title was not recognised as a clarification requirement.

The query extraction and missing-title handling were corrected. The expected-outcome evaluation was also updated to check the actual response and database outcome.

The final ReAct result improved from 6/8 (75%) before the fixes to 8/8 (100%) after the fixes.

### Evidence files

| Evidence | File |
|---|---|
| Scenario definitions | `experiments/task3_multistep_cases.csv` |
| Before-fix CSV | `experiments/task3_comparison_results_before_fix.csv` |
| Before-fix summary | `experiments/task3_comparison_summary_before_fix.json` |
| After-fix CSV | `experiments/task3_comparison_results_after_fix.csv` |
| After-fix summary | `experiments/task3_comparison_summary_after_fix.json` |
| Experiment implementation | `experiments/task3_baseline_vs_react.py` |

## 3(d) Failure handling, confirmation and restart

### Confirmation and cancellation

A reservation is not performed merely because the customer requests it. The workflow first persists the task and returns `awaiting_confirmation`.

Cancellation is also persisted. The cancellation test verifies that no reservation is created.

### Duplicate request handling

R06 exercises duplicate reservation handling with the same request key. The database returns an already-processed result rather than creating another reservation.

### Fresh-process recovery

R08 uses a separate Python process to resume the persisted ReAct task.

The workflow retrieves the saved task state using both task ID and customer ID, then continues from the saved execution state.

The experiment records:

`Fresh-process resume: completed`

This demonstrates persistence and recovery across a process boundary, rather than only resuming an in-memory object.

### Automated test evidence

The Task 3 unit test suite passed:

**10/10 tests passed.**

The tests cover:
- Duplicate request idempotency.
- Customer-scoped fines.
- Invalid customer and book IDs.
- Ambiguous book selection and resume.
- Persistent cancellation.
- Multi-step reservation with confirmation.
- Reservation confirmation enforcement.
- Saved-state resume.
- Unknown-book failure handling.

## Experimental limitations

1. The baseline and ReAct implementations are deterministic. This experiment does not measure LLM planning or model-internal reasoning.
2. Tool-call counts represent workflow/tool execution, not model reasoning steps.
3. Latency is local execution time, including orchestration overhead. It is not a production SLA or a cloud-model latency benchmark.
4. R06 exercises idempotency at the tool boundary using the same request key.
5. R08 uses a fresh Python process to verify persisted task recovery.
6. The eight scenarios provide a focused functional comparison, not a statistically representative production evaluation.

## Conclusion

The experiment demonstrates the value of ReAct-style orchestration for multi-step library workflows. The deterministic baseline is simpler and performs well for individual operations, while ReAct supports dependent tool calls, clarification, explicit confirmation, persisted execution state and recovery.

After correcting compound-request extraction and missing-title handling, the ReAct implementation met all eight expected scenario outcomes while retaining 100% of the defined safety checks.

The trade-off is additional tool execution and orchestration latency. For ServiceMate's multi-step reservation workflow, the improved task completion and controlled execution justify this additional complexity.