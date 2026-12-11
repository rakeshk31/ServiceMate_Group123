"""Task 5(c): estimate monthly model cost from measured experiment token usage."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from task5_model_eval import PRICES_USD_PER_MILLION

RESULTS = ROOT / "experiments" / "task5_model_comparison_results.json"
OUT = ROOT / "experiments" / "task5_monthly_cost_estimate.json"
DAILY_REQUESTS = 100
DAYS_PER_MONTH = 30
MODEL = "gpt-5.4-mini"  # set to the model recommended by your measured results

if not RESULTS.exists():
    raise SystemExit("Run task5_model_comparison.py first; monthly cost uses measured token counts.")
data = json.loads(RESULTS.read_text(encoding="utf-8"))

def estimate(key):
    s = data["runs"][key]["summary"]
    # Average measured tokens per evaluated request, scaled to assumed workload.
    in_month = s["input_tokens"] / s["cases"] * DAILY_REQUESTS * DAYS_PER_MONTH
    out_month = s["output_tokens"] / s["cases"] * DAILY_REQUESTS * DAYS_PER_MONTH
    rates = PRICES_USD_PER_MILLION[MODEL]
    cost = (in_month * rates["input"] + out_month * rates["output"]) / 1_000_000
    return {"model_priced": MODEL, "measured_from_run": key,
            "daily_requests": DAILY_REQUESTS, "days_per_month": DAYS_PER_MONTH,
            "monthly_requests": DAILY_REQUESTS * DAYS_PER_MONTH,
            "avg_input_tokens_per_request": round(s["input_tokens"] / s["cases"], 2),
            "avg_output_tokens_per_request": round(s["output_tokens"] / s["cases"], 2),
            "monthly_input_tokens": round(in_month), "monthly_output_tokens": round(out_month),
            "input_rate_usd_per_million": rates["input"],
            "output_rate_usd_per_million": rates["output"],
            "monthly_cost_usd": round(cost, 6)}

before = estimate(f"{MODEL}:baseline_prompt")
after = estimate(f"{MODEL}:optimized_prompt")
payload = {"assumptions": "100 user requests/day, 30 days/month, one LLM call per request, standard API rates, no retries/tools/tax/currency conversion.",
           "before_optimization": before, "after_optimization": after,
           "savings_usd": round(before["monthly_cost_usd"] - after["monthly_cost_usd"], 6),
           "savings_percent": round((1-after["monthly_cost_usd"]/before["monthly_cost_usd"])*100, 2) if before["monthly_cost_usd"] else 0}
OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
print(json.dumps(payload, indent=2))
