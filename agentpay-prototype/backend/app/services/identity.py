def verify_provider(p):
    c = p["credential"]
    checks = {
        "did_present": p.get("identity", "").startswith("did:"),
        "credential_valid": bool(c.get("valid")),
        "not_revoked": not bool(c.get("revoked")),
        "trusted_issuer": c.get("issuer") == "Neural Ninjas Demo Issuer",
        "allowlisted": bool(p.get("allowlisted")),
    }
    return {
        "verified": all(checks.values()),
        "checks": checks,
        "method": "seeded demo checks; not cryptographic W3C VC verification",
    }
