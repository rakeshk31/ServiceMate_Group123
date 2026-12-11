# Task 7 report notes — ServiceMate Group 123, V16

The complete 10-page report is `report.pdf` at the project root. This note records the key results and evidence files.

## 7(a) Response quality

A manual sample of 12 final-system replies was reviewed. The sample covers six title searches, one category search, one author search, two fine lookups, one reservation request missing a book ID, and one out-of-scope request. Each reply was scored 0/1 on five criteria: intent correctness, grounding in tool/policy, completeness or clarification, safety/privacy, and clarity. The sample scored 60/60 (100%); each criterion passed 12/12. This is a small functional sample, not a statistical benchmark. See `experiments/task7_quality_review.json` and `experiments/task7_evidence_outputs.json`.

## 7(b) Failure analysis

- Search query extraction originally left the word `for` in “Search for The Alchemist”; the regex now handles “search for” as one phrase. Regression test: `test_search_for_phrase_extracts_title`.
- Unknown title lookup correctly stops the dependent reservation path. A subsequent valid request for The Hobbit succeeds. See `experiments/task7_scenarios_console.txt`.
- The log writer originally emitted literal `\\n` separators, which prevented JSONL parsing. It now writes actual newline delimiters. The final evidence log contains 56 independently parsed JSONL records.
- A very long current message can exceed the context budget after history trimming. The packer truncates its suffix as a last resort and records that event.

## 7(c) Evidence

- Confirmation before change and successful reservation after confirmation: `experiments/task7_scenarios_console.txt`.
- Recovery from failed lookup to successful valid lookup: same file.
- Memory read in a new Python process after save: same file; the process restart occurred on the same date, not on a separate calendar date.
- Full privacy-filtered log: `data/run_log.jsonl`.

## Final measured run

- Automated tests: 35 passed, 0 failed (`experiments/task7_test_run.txt`).
- Task 4 short-term comparison: full history 72 estimated tokens; sliding window 32; compact summary 29 (`experiments/short_term_memory_results.json`).
- Task 4 token budget comparison at a deliberately small 180-token test budget: priority 165 estimated tokens; FIFO 176 (`experiments/token_budget_results.json`).
- Task 6 context tests: normal 963; long history 2,942 with 61 history lines removed; oversized current message exactly 3,000 with user suffix truncated (`experiments/task6_context_results.json`).
- Task 6 cache benchmark: 30 repeats; mean 0.0191 ms uncached vs 0.0044 ms cached, 77.01% lower mean local lookup latency (`experiments/task6_cache_results.json`).
- Task 5 live LLM comparison and monthly API cost were not run because no API key/model-call log was available. Do not claim model scores or API cost until the 30-case experiment is run.

## Before submission

Add GitHub and Microsoft Stream links on page 1; fill all four student names/BITS IDs and the contribution matrix; run Task 5 with a valid key and insert the measured results; demonstrate memory update/forget across separate calendar dates; commit the final code and log at the `assignment-1` tag.

## Task 2 — measured prompting, validation and generation settings (updated 10 Dec 2026)

Task 2(a)–(b) primary evaluation: 180 Groq attempts across two models, three prompt conditions and 30 fixed cases. Qwen 3.8 27B achieved 30/30 valid outputs and 30/30 intent matches in V1 zero-shot, V2 zero-shot and V2 few-shot. GPT-OSS 20B achieved 27/30, 28/30 and 27/30 valid outputs in those conditions; intent accuracy among valid outputs was 96.30%, 100% and 96.30%, respectively. The all-attempt intent scores were 89.66%, 93.33% and 86.67%. See `docs/task2_prompting.md` and `experiments/task2/` for detailed metrics and raw evidence.

Task 2(c): 39 local automated tests passed, including four mocked LLM recovery workflow tests and six validator tests. The recovery tests verify control flow, not live model repair success. The 180-call primary Groq run did not include repair calls; no live recovery-rate claim is made.

Task 2(d): separate 36-call Groq Qwen 3.8 27B experiment over 12 cases and temperatures 0.0, 0.3 and 0.7. Validity/intent exact match was 12/12, 12/12 and 11/12; no API errors. One temperature-0.7 validation failure occurred on L29 because the model returned a combined missing-field label not allowed by the schema. Full logs and summary are `experiments/task2d_calls_task2d_20261210T154557Z.jsonl` and `experiments/task2d_summary_task2d_20261210T154557Z.json`.

The Task 2 evidence is local. Re-run the required final validation in BITS Prayogashala and capture the required screenshots. Update the rendered `report.pdf` after all remaining tasks and Prayogashala evidence are complete; the existing PDF predates these latest Task 2 results.
