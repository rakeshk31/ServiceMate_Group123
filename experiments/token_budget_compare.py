"""Compare priority-based truncation with simple oldest-first truncation."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from servicemate import tok, SYSTEM_PROMPT
TEST_BUDGET=180  # deliberately constrained test budget to force observable trimming
parts={"system":SYSTEM_PROMPT,"current_user":"Reserve The Alchemist after checking availability",
       "recent_history":"User: Find The Alchemist\nAssistant: It is available\nUser: Please reserve it",
       "long_term_memory":"preference=fiction; preferred_language=English",
       "tool_results":"B001 The Alchemist available=true",
       "old_history":"User: hello\nAssistant: hello\nUser: thanks\nAssistant: welcome"}
BUDGET={"system":500,"current_user":300,"recent_history":500,"long_term_memory":200,"tool_results":300,"reply_reserve":400,"overhead":400}
def priority_strategy():
    kept=parts.copy()
    # Oldest/least relevant context removed first; preserve current user and authoritative tool result.
    removed=[]
    for key in ("old_history","long_term_memory","recent_history"):
        if sum(tok(v) for v in kept.values())+tok("[reply reserve]")+tok("[overhead]")>TEST_BUDGET:
            removed.append(key); kept[key]=""
    return kept,removed
def fifo_strategy():
    kept=parts.copy(); removed=[]
    for key in ("old_history","recent_history","long_term_memory","tool_results"):
        if sum(tok(v) for v in kept.values())+tok("[reply reserve]")+tok("[overhead]")>TEST_BUDGET:
            removed.append(key); kept[key]=""
    return kept,removed
def main():
    results={}
    for name,fn in (("priority",priority_strategy),("fifo",fifo_strategy)):
        kept,removed=fn()
        results[name]={"estimated_tokens":sum(tok(v) for v in kept.values())+tok("[reply reserve]")+tok("[overhead]"),"test_budget":TEST_BUDGET,
                       "removed":removed,"kept_parts":{k:tok(v) for k,v in kept.items()}}
    out=Path(__file__).parent/"token_budget_results.json"
    out.write_text(json.dumps(results,indent=2),encoding="utf-8")
    print(json.dumps(results,indent=2))
if __name__=="__main__": main()
