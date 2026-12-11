# Task 5 – Model Comparison, Optimisation and Monthly Cost
**ServiceMate V16 | Group 123**

## Files added

| File | Purpose | Task |
|---|---|---|
| `task5_model_eval.py` | Shared API call, schema validation, quality scoring, latency/token/cost measurement | 5(a), 5(b), 5(c) |
| `prompts/system_prompt_optimized.txt` | Compact system prompt used for optimisation experiment | 5(b) |
| `experiments/task5_test_cases.csv` | Fixed 30-case evaluation set copied from Task 2 | 5(a), 5(b) |
| `experiments/task5_model_comparison.py` | Calls two LLMs on identical cases and tests baseline vs compact prompt | 5(a), 5(b) |
| `experiments/task5_cost_estimator.py` | Scales measured tokens to a monthly workload | 5(c) |
| `experiments/task5_model_comparison_results.json` | Generated actual evaluation measurements | 5(a), 5(b) |
| `experiments/task5_monthly_cost_estimate.json` | Generated monthly cost estimate | 5(c) |

## 5(a) Model comparison plan

Models: `gpt-5.4-mini` and `gpt-5.2`. Both receive the same 30 user messages from `task5_test_cases.csv`, the same baseline system prompt, the same JSON output contract and the same output-token ceiling. They are compared using:

- **Quality:** primary-intent accuracy, entity extraction accuracy, missing-detail/clarification accuracy and schema-valid rate. These are directly relevant because the model interprets library requests and must not invent missing book details.
- **Speed:** wall-clock latency per API request; report mean, median (p50) and p95. The experiment is sequential, so latency includes network/API variation and is not a controlled hardware benchmark.
- **Cost:** provider-reported input and output token counts multiplied by the standard API price per million tokens. The rates currently configured (USD per 1M tokens) are gpt-5.4-mini: $0.375 input / $2.25 output; gpt-5.2: $0.875 input / $7.00 output. They are based on the official [OpenAI API pricing page](https://developers.openai.com/api/docs/pricing) checked on 7 December 2026; verify again before submission because rates and model availability can change.

Recommend the model with the best balance of quality and latency/cost. Do not choose on price alone: schema validity and intent accuracy are safety-relevant. A quality tie can justify the cheaper/faster model. The script prints the measured evidence; do not write invented scores in the report.

## 5(b) Optimisation

Optimisation: **compact prompt / remove few-shot examples**. The original Task 2 prompt plus two examples is used as the baseline. The compact prompt preserves the same identity, reservation-confirmation, no-hallucination, multi-request, clarification and JSON-output rules but removes repeated wording and example turns. The output ceiling remains unchanged, so the test isolates prompt/input reduction rather than intentionally shortening answers.

The experiment evaluates both models with both prompt variants. For the recommended model, compare:
- primary-intent, entity, missing-detail and schema-valid rates (quality must not fall materially; ideally remain equal on this test set)
- average input tokens and total tokens per request
- mean and p95 latency
- measured API cost per request

If compact prompt reduces tokens but lowers quality, do not claim it is lossless; revise the compact prompt and rerun. The 30-case set is a small fixed evaluation set, not proof of general performance.

## 5(c) Monthly cost assumptions

The estimator assumes **100 user requests/day × 30 days = 3,000 requests/month**, one model call per request, standard API pricing, and no retries, tool calls, taxes, hosting, or currency conversion. It uses average input/output tokens actually reported by the model for the 30 test cases, scaled to 3,000 requests. It compares baseline-prompt and compact-prompt usage for the selected model.

Formula:

`Monthly USD = (monthly_input_tokens × input_USD_per_1M + monthly_output_tokens × output_USD_per_1M) / 1,000,000`

The generated JSON reports before/after cost and percentage savings. Update `MODEL` in `task5_cost_estimator.py` if your measured recommendation differs. Cost estimates are approximate workload projections, not a bill forecast.

## Run in Google Colab

1. Upload/extract the Task 5 project ZIP.
2. Install dependencies and set your API key securely (do not paste it into a notebook saved/shared):

```python
!pip install -r requirements.txt
import os, getpass
os.environ["OPENAI_API_KEY"] = getpass.getpass("OpenAI API key: ")
```

3. Run the 120-call comparison (30 cases × 2 models × 2 prompts):

```python
!python experiments/task5_model_comparison.py
```

4. Set `MODEL` in `experiments/task5_cost_estimator.py` to the recommended model, then run:

```python
!python experiments/task5_cost_estimator.py
```

5. Include the generated JSON files and actual console outputs in the report. API calls are billable. Check model availability and pricing before running. If a model ID is unavailable for your API project, replace it in `MODEL_CHOICES` and update its rates from the official pricing page.

## Limitations

- The model calls are real and billable; the generated result files do not exist until the experiment is run with a valid API key.
- The dataset has 30 fixed cases and uses the first extracted request for primary-intent scoring. Multi-intent order and unsupported-part handling should also be manually inspected for representative examples.
- Entity scoring is exact substring matching against the expected title/ID/author/genre field; this is simple and may penalize harmless paraphrases.
- Latency varies with network, service load, region and API queueing.
- This evaluates request understanding, not end-to-end book search, reservation execution or fine calculation.
