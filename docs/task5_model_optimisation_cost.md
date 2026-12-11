# Task 5 – Model Comparison, Optimisation and Monthly Cost

**ServiceMate V16 | Group 123**

## 1. Objective

Evaluate two language models for ServiceMate's request-understanding task, measure the impact of prompt optimisation, and estimate monthly inference costs using measured token consumption.

The experiments documented here reuse the controlled Groq evaluation performed for Task 2 (`servicemate_task2_groq_20261210`). They are not a separate independent model evaluation.

## 2. Evidence files

| File | Purpose |
|---|---|
| `experiments/task2/groq_task2_summary_servicemate_task2_groq_20261210.json` | Consolidated model evaluation results |
| `experiments/task2/groq_task2_results_servicemate_task2_groq_20261210.csv` | Per-case evaluation results |
| `experiments/task2/groq_task2_calls_servicemate_task2_groq_20261210.jsonl` | Individual API-call evidence |
| `experiments/task5_offline_parser_results.json` | Offline baseline versus improved rule-based parser |
| `experiments/task5_cost_estimator.py` | Monthly cost calculation using measured Groq tokens |
| `experiments/task5_monthly_cost_estimate.json` | Generated monthly cost projection |
| `experiments/task5_test_cases.csv` | Fixed 30-case evaluation dataset |

## 3. Task 5(a) – Model comparison

### Experimental setup

- Provider: Groq
- Models: `openai/gpt-oss-20b` and `qwen/qwen3.8-27b`
- Dataset: 30 fixed ServiceMate request-understanding cases
- Temperature: 0
- Maximum completion tokens: 1,200
- Conditions: V1 zero-shot, V2 zero-shot and V2 few-shot
- Total primary API attempts: 180
- Recovery calls: excluded

For a direct model comparison, both models' V1 zero-shot results are compared below. This keeps the prompt version and prompting approach consistent.

### Model comparison results

| Metric | GPT-OSS 20B | Qwen 3.8 27B |
|---|---:|---:|
| Valid outputs | 90.00% | 100.00% |
| Intent accuracy on valid outputs | 96.30% | 100.00% |
| Entity accuracy | 92.59% | 96.67% |
| Clarification accuracy | 81.48% | 96.67% |
| Mean latency | 1,297.75 ms | 687.61 ms |
| Total tokens across 30 cases | 24,041 | 15,840 |
| API errors | 1 | 0 |
| Validation errors | 2 | 0 |

### Interpretation

Qwen 3.8 27B performed better on the evaluated dataset:

- It achieved 100% valid outputs compared with 90% for GPT-OSS 20B.
- It achieved higher measured intent, entity and clarification accuracy.
- Its mean latency was lower in this experiment.
- It consumed fewer total tokens across the 30 cases.

Qwen 3.8 27B is therefore the preferred candidate for the evaluated workload.

This conclusion is limited to the fixed 30-case dataset. It does not establish universal model superiority or production-level reliability.

### Additional GPT-OSS observation

GPT-OSS V2 zero-shot achieved 93.33% valid outputs and 100% intent accuracy on valid outputs. This demonstrates that prompt changes also affected its measured performance.

## 4. Task 5(b) – Prompt optimisation

### Optimisation approach

The experiment compares two prompting approaches using Qwen 3.8 27B and the same V2 prompt version:

- Before optimisation: few-shot prompting with two examples.
- After optimisation: zero-shot prompting without the two examples.

The purpose is to reduce repeated prompt context while preserving the instructions and JSON output contract.

### Measured results

| Metric | Before: Few-shot | After: Zero-shot |
|---|---:|---:|
| Valid output rate | 100.00% | 100.00% |
| Intent accuracy | 100.00% | 100.00% |
| Entity accuracy | 96.67% | 96.67% |
| Clarification accuracy | 100.00% | 100.00% |
| Mean latency | 907.30 ms | 1,432.73 ms |
| Input tokens | 27,117 | 17,607 |
| Output tokens | 2,964 | 3,034 |
| Total tokens | 30,081 | 20,641 |

### Token reduction

Total token reduction:

`(30,081 - 20,641) / 30,081 × 100 = 31.38%`

Input token reduction:

`(27,117 - 17,607) / 27,117 × 100 = 35.07%`

The zero-shot approach reduced total token consumption by 31.38% while maintaining the same measured quality scores on the 30-case dataset.

### Trade-off

Mean latency increased from 907.30 ms to 1,432.73 ms in the zero-shot run.

Therefore:

- Token consumption improved.
- Measured quality remained unchanged.
- Latency did not improve in this run.

The experiment supports a prompt-token and cost optimisation claim, not a latency optimisation claim.

## 5. Task 5(c) – Monthly cost estimation

### Workload assumptions

| Parameter | Assumption |
|---|---:|
| Requests per day | 100 |
| Days per month | 30 |
| Monthly requests | 3,000 |
| Model calls per request | 1 |
| Currency | USD |

The calculation uses average input and output tokens measured in the 30-case Qwen V2 experiments, scaled to 3,000 requests per month.

### Pricing assumptions

The estimator uses the following Groq pricing values, in USD per million tokens:

| Token type | Rate |
|---|---:|
| Input | $0.80 |
| Output | $4.00 |

These are the rates configured for the estimate. Model pricing and availability should be rechecked against Groq's published pricing before production use.

### Cost calculation

Formula:

`Monthly cost = (monthly input tokens × input rate + monthly output tokens × output rate) / 1,000,000`

#### Before optimisation – Few-shot

- Average input tokens/request: 903.90
- Average output tokens/request: 98.80
- Monthly input tokens: 2,711,700
- Monthly output tokens: 296,400
- Monthly input cost: $2.16936
- Monthly output cost: $1.18560

**Total projected monthly cost: $3.35496**

#### After optimisation – Zero-shot

- Average input tokens/request: 586.90
- Average output tokens/request: 101.13
- Monthly input tokens: 1,760,700
- Monthly output tokens: 303,400
- Monthly input cost: $1.40856
- Monthly output cost: $1.21360

**Total projected monthly cost: $2.62216**

### Monthly savings

- Before optimisation: $3.35496
- After optimisation: $2.62216
- Monthly savings: $0.73280
- Percentage savings: 21.84%

The projected monthly cost decreases by 21.84% under the assumed workload.

## 6. Offline parser improvement – Supporting evidence

A separate offline rule-based parser experiment was performed using the same 30-case dataset.

| Metric | Baseline parser | Improved parser |
|---|---:|---:|
| Correct predictions | 19/30 | 30/30 |
| Incorrect predictions | 11/30 | 0/30 |
| Accuracy | 63.33% | 100.00% |

This represents an improvement of 36.67 percentage points.

This is evidence of rule-based parser improvement. It is not an LLM comparison and is not included in the Groq monthly cost calculation.

## 7. Limitations and reliability considerations

1. The evaluation uses a fixed dataset of 30 cases; results may not generalise to all customer requests.
2. Intent accuracy on valid outputs excludes invalid outputs. Valid-output rate must therefore be considered alongside accuracy.
3. API errors, JSON parsing errors and validation errors affect the overall reliability of the model response.
4. Latency is affected by provider load, network conditions and API queueing.
5. The evaluation measures request understanding, not end-to-end search, reservation execution or fine calculation.
6. The monthly cost estimate assumes one model call per request and excludes retries, tool calls, hosting, taxes and currency conversion.
7. Monthly cost is a workload projection, not a guaranteed invoice.
8. Pricing and model availability can change and should be verified before deployment.

## 8. Conclusion

The controlled evaluation indicates that Qwen 3.8 27B was the stronger candidate on the tested ServiceMate request-understanding dataset.

Removing few-shot examples from the Qwen V2 prompt reduced total token consumption by 31.38% without reducing measured quality scores. The estimated monthly inference cost decreased from $3.35496 to $2.62216 at 3,000 requests per month, a projected saving of 21.84%.

The optimisation involved a latency trade-off: the zero-shot run was slower in this experiment. Model selection and prompt optimisation should therefore consider quality, token usage, latency and cost together.

**Overall finding:** The experiments demonstrate a measurable reduction in prompt token consumption and projected inference cost while preserving the measured quality scores on the fixed evaluation dataset.