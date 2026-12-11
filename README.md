# ServiceMate V16 — Library Services

**BITS Pilani | AIMLCZG521 — Conversational AI | Group Assignment 1**  
**Group:** 123 · **Variant:** V16 — Library Services with a Small Context Window

ServiceMate is an academic conversational library-services prototype. It supports book search, reservation workflows, customer-fine enquiries, conversation state, consent-based long-term preferences, and a constrained context window.

> **Prototype notice:** This project uses synthetic customer and library data. It is not a production library system.

## 1. Features

- Book search, reservation and customer-fine enquiries.
- ReAct-style tool execution with clarification and reservation confirmation.
- Input validation and request/idempotency handling.
- Short-term conversation state and pending-action management.
- Consent-based long-term preference storage, updating and forgetting.
- V16 context management with a 3,000-token estimated budget.
- 400-token response reserve and 400-token overhead.
- 30-second TTL cache for read-only book-search and customer-fine lookups.
- Experiment scripts, test suites and supporting evidence.

## 2. Project structure

| Area | Main files |
|---|---|
| Streamlit UI | `app.py` |
| Library operations and CLI | `servicemate.py` |
| ReAct workflow and tools | `task3_react.py`, `task3_tools.py` |
| Intent validation | `validators.py`, `improved_parser.py` |
| Context management | `context_manager.py` |
| Memory management | `memory_manager.py` |
| Read cache | `read_cache.py` |
| LLM integration | `llm_handler.py`, `groq_eval_client.py` |
| Intent schema | `schemas/intent_schema.json` |
| Tests | `tests/` |
| Experiments | `experiments/` |
| Documentation | `docs/` |

## 3. Environment setup

Requires Python 3.10 or later.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Configure only the API keys required for the experiments you intend to execute:

```dotenv
GROQ_API_KEY=your_groq_api_key
GEMINI_API_KEY=your_gemini_api_key
OPENAI_API_KEY=your_openai_api_key
```

Never commit `.env` or real API credentials.

Provider-specific dependencies are available in:

- `requirements-groq.txt`
- `requirements-gemini.txt`
- `requirements-openai.txt`

See `docs/provider_configuration.md` for provider responsibilities.

## 4. Run the application

```powershell
streamlit run app.py
```

Demo customer IDs include `C100` and `C200`. All customer and library records are synthetic. The application initializes its SQLite database through its database setup path. Local database files are excluded from Git.

### CLI examples

```powershell
python servicemate.py --message "Search The Alchemist" --customer C100

python servicemate.py --message "Check my fines" --customer C100

python servicemate.py --message "Reserve this book" --customer C100 --book-id B001 --confirm --request-key C100-B001-001
```

Use the Streamlit interface to demonstrate interactive clarification and confirmation.

## 5. Run tests

Run the complete unit-test suite:

```powershell
python -m unittest discover -s tests -v
```

Run individual task test modules:

```powershell
python -m unittest discover -s tests -p "test_task3.py" -v
python -m unittest discover -s tests -p "test_task4.py" -v
python -m unittest discover -s tests -p "test_task6.py" -v
```

Some provider-specific checks require valid API credentials and network access.

## 6. V16 context-window implementation

`context_manager.py` enforces an estimated maximum context budget of 3,000 tokens, including a 400-token response reserve and 400-token overhead.

When the budget is exceeded, lower-priority context is trimmed and the removed sections are recorded for inspection.

**Measurement limitation:** The current estimator is a character-based approximation (approximately four characters per token), not the exact tokenizer for every evaluated model. Treat these context figures as estimates.

## 7. Assignment implementation and evidence

- **Task 1:** `docs/task1.md`
- **Task 2:** `docs/task2_prompting.md`; experiment calls, CSVs and summaries are under `experiments/task2/`.
- **Task 3:** `docs/task3_tools_react.md`
- **Task 4:** `docs/task4_state_memory.md`
- **Task 5:** `docs/task5_model_optimisation_cost.md`
- **Task 6:** `docs/task6_challenge_improvement.md`
- **Task 7:** `docs/task7_report_notes.md`

Task 5 includes an offline parser comparison in `experiments/task5_offline_parser_results.json`. The separate OpenAI model-comparison script is `experiments/task5_model_comparison.py`; it requires `OPENAI_API_KEY` and makes billable API calls. Do not interpret offline parser results as live LLM model-comparison results.

Regenerate Task 6 experiments with:

```powershell
python experiments/task6_context_stress.py
python experiments/task6_cache_benchmark.py
```

Experiment outputs belong to their respective runs. Preserve run IDs and timestamps, and do not combine results from different runs without documenting the methodology.

## 8. Reproducibility and submission

- Run tests from the repository root.
- Preserve original experiment logs.
- Retain model IDs, run IDs, timestamps and measurement methodology when reporting results.
- Include the required report, source snapshot, test plan/data, logs and video link in the final assignment package.
- Use `.env.example` as the configuration template.
- Never include `.env`, API keys, `.venv`, local SQLite databases or machine-specific caches in the submission archive.

## 9. Known limitations

- Customer IDs are demo inputs, not authenticated identities. A production implementation requires authentication, authorization and audit controls.
- Context token counts are estimated rather than calculated using each model's native tokenizer.
- External model availability, pricing, latency and versions can change.
- All library and customer data is synthetic and intended only for academic evaluation.