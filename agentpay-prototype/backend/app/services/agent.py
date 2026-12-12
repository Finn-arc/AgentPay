from app.services.discovery import discover

def create_intent(task, budget, token="USDC"):
    # Deterministic fallback: no external LLM call is made in this build.
    return {
        "task": task.strip(),
        "budget": float(budget),
        "token": token,
        "expires_in_hours": 2,
        "allowed_provider_ids": [],
        "planner": "deterministic-fallback",
        "explanation": "Converted user input into a structured purchase intent; no external LLM was called.",
    }

def plan(intent):
    offers = discover(intent["task"], intent["budget"], intent.get("allowed_provider_ids"))
    eligible = [p for p in offers if p["identity_verified"] and p["within_budget"]]
    return {
        "intent": intent,
        "offers": offers,
        "recommendation": eligible[0]["id"] if eligible else None,
        "reason": "Highest-ranked verified provider within budget." if eligible else "No provider passed identity and budget checks.",
    }
