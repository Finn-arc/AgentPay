from datetime import datetime, timezone

def evaluate(intent, p, expires_at=None):
    checks = {
        "within_budget": p["price"] <= intent["budget"],
        "supported_token": intent["token"] == "USDC",
        "provider_allowed": not intent.get("allowed_provider_ids") or p["id"] in intent["allowed_provider_ids"],
        "recipient_present": bool(p.get("identity")),
        "credential_valid": p["credential"]["valid"] and not p["credential"]["revoked"],
        "provider_allowlisted": p["allowlisted"],
    }
    if expires_at:
        checks["policy_not_expired"] = datetime.fromisoformat(expires_at) > datetime.now(timezone.utc)
    return {
        "approved": all(checks.values()),
        "checks": checks,
        "max_budget": intent["budget"],
        "proposed_amount": p["price"],
        "recipient": p["identity"],
        "token": intent["token"],
    }
