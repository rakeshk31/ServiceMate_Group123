# Task 6 — V16 Special Challenge and Own Improvement

**Team:** Group 123, Variant V16  
**Domain:** Library services  
**Variant challenge:** Small context window

## 6.1 Special challenge: enforce the 3,000-token context limit in code

The assignment's V16 rule requires the complete prompt to fit within 3,000 tokens, including a 400-token reply reserve. `context_manager.py` now builds the prompt sections and enforces this limit at runtime. The 400-token reply reserve and 400-token safety/formatting overhead reserve are included in the total. The current token estimator is the project's reproducible approximation of four characters per token; it is not a model-specific tokenizer.

### Trimming policy

1. Keep the system rules and current user request as high priority.
2. Remove the oldest conversation-history lines first.
3. If still over budget, remove memory lines, then tool-output lines.
4. For an exceptionally long single user message, preserve its beginning (normally the intent) and truncate its end as a last resort.
5. Record the token estimate, section allocation, sections trimmed and tokens removed. The log stores section names/counts, not the discarded customer text.

`servicemate.fit_context()` now delegates to `context_manager.build_context()`. This is a code-level change, not only a prompt edit.

### Test cases and expected versus actual

Run `python experiments/task6_context_stress.py`. The generated evidence is `experiments/task6_context_results.json`.

| Test | Expected | Actual result |
|---|---|---|
| Normal turn | Fit below 3,000; no trimming needed | 963 estimated tokens; no sections removed |
| Long history (80 synthetic turns) | Stay within 3,000; oldest history removed first; preserve current request | 2,942 tokens; 61 oldest history lines removed; current request retained |
| Edge: extremely long current message | Stay within 3,000 and report truncation | Exactly 3,000 tokens; user-message suffix truncated; beginning of request retained |

All three tests reported `within_budget: true`. The edge case is important because a very long current message can exceed the budget even after all older context is removed.

### Design decision forced by the challenge

We prioritised the current user request and system safety rules over historical context. Oldest history is removed first because it is usually least relevant to the current turn. Memory is kept longer than history because it can contain durable preferences. An oversized current message is truncated only as a last resort, and its beginning is retained to preserve the request's intent. A production version should additionally tell the user when the request was truncated and ask them to resend missing details.

## 6.2 Own improvement: TTL cache for read-only library lookups

Beyond the assignment brief, we added `read_cache.py`, a small in-memory time-to-live (TTL) cache for read-only book-search and customer-fines lookups. The cache lifetime is 30 seconds. Cache keys include the search query or customer ID so one customer's fine result cannot be returned for another customer. Successful reservations invalidate the book-search cache because availability has changed. Write operations are never served from cache; reservation confirmation and database idempotency remain authoritative.

### Why this improvement?

Repeated identical read-only queries need not execute the same SQLite lookup repeatedly. This is a simple latency optimisation that does not change the answer content. It also demonstrates caching and cache invalidation from the course's system-optimisation topics.

### Measured effect

Run `python experiments/task6_cache_benchmark.py`. It performs 30 uncached SQLite searches and 30 cached lookups after warming the cache. The measured run in this package produced:

| Measure | Uncached | Cached |
|---|---:|---:|
| Mean lookup latency | 0.0260 ms | 0.0074 ms |
| Median lookup latency | 0.0158 ms | 0.0043 ms |

Mean local lookup latency decreased by **71.43%** in the final packaged run. Results are machine- and load-dependent; the measurement is a local SQLite microbenchmark and does not claim a reduction in remote LLM latency. The output is saved in `experiments/task6_cache_results.json`.

## 6.3 Tests

The Task 6 test suite checks the 3,000-token bound, long-history trimming, oversized-user-message edge case, cache hit consistency, TTL expiry and cache invalidation.

```bash
python -m unittest discover -s tests -p "test_task6.py" -v
python -m unittest discover -s tests -v
python experiments/task6_context_stress.py
python experiments/task6_cache_benchmark.py
```

The packaged run passed all **5 Task 6 tests** and all **34 project tests**. Re-run the commands in your Colab environment and retain the newly generated JSON evidence for your final report.

## Limitations

- Token counts use a four-characters-per-token approximation, not the tokenizer for each LLM tested in Task 5. State this limitation in the report.
- The cache is process-local and resets when the application restarts. A multi-worker deployment would need a shared cache or accept per-worker caches.
- Cache TTL and local benchmark numbers should be treated as demonstration settings, not production service-level guarantees.
