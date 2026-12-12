from app.services.catalog import PROVIDERS

def discover(task, budget, allowed=None):
    words = set(task.lower().replace(",", " ").split())
    out = []
    for p in PROVIDERS:
        if allowed and p["id"] not in allowed:
            continue
        overlap = len(words & set(p["description"].lower().replace(",", " ").split()))
        trusted = p["credential"]["valid"] and not p["credential"]["revoked"] and p["allowlisted"]
        within = p["price"] <= budget
        score = round(min(0.55 + overlap * 0.025 + (0.20 if trusted else 0) + (0.10 if within else 0) + p["rating"] * 0.01, 0.99), 2)
        out.append({**p, "match_score": score, "within_budget": within, "identity_verified": trusted})
    return sorted(out, key=lambda p: (not p["identity_verified"], not p["within_budget"], -p["match_score"], p["price"]))
