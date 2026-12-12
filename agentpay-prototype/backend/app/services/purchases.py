from datetime import datetime, timedelta, timezone
from uuid import uuid4
from fastapi import HTTPException
from app.db.database import get_purchase, save_purchase
from app.services.catalog import get_provider
from app.services.identity import verify_provider
from app.services.policy import evaluate
from app.services.audit import record

def now():
    return datetime.now(timezone.utc).isoformat()

def prepare(intent, pid):
    p = get_provider(pid)
    if not p:
        raise HTTPException(404, "Provider not found")
    ident = verify_provider(p)
    policy = evaluate(intent, p)
    if not ident["verified"]:
        record("PROVIDER_REJECTED", None, p["name"] + " failed identity checks")
        raise HTTPException(403, {"message": "Provider identity/credential verification failed", "identity": ident})
    if not policy["approved"]:
        record("POLICY_REJECTED", None, p["name"] + " failed policy checks")
        raise HTTPException(422, {"message": "Purchase blocked by policy", "policy": policy})
    created = now()
    expires = (datetime.now(timezone.utc) + timedelta(hours=intent["expires_in_hours"])).isoformat()
    r = {
        "id": str(uuid4()),
        "task": intent["task"],
        "budget": intent["budget"],
        "token": intent["token"],
        "provider": p,
        "amount": p["price"],
        "status": "PENDING_APPROVAL",
        "created_at": created,
        "updated_at": created,
        "expires_at": expires,
        "identity_verification": ident,
        "policy": policy,
        "delivery": None,
        "settlement": {"mode": "DEMO_LEDGER", "reference": None, "on_chain": False},
    }
    save_purchase(r)
    record("PURCHASE_PREPARED", r["id"], "Purchase prepared; awaiting human approval")
    return r

def approve(pid, approved):
    r = get_purchase(pid)
    if not r:
        raise HTTPException(404, "Purchase not found")
    if r["status"] != "PENDING_APPROVAL":
        raise HTTPException(409, "Purchase is not awaiting approval")
    if not approved:
        r["status"] = "REJECTED_BY_USER"
        r["updated_at"] = now()
        save_purchase(r)
        record("USER_REJECTED", pid, "Human declined purchase")
        return r
    if datetime.fromisoformat(r["expires_at"]) <= datetime.now(timezone.utc):
        r["status"] = "EXPIRED"
        r["updated_at"] = now()
        save_purchase(r)
        raise HTTPException(410, "Purchase authorization expired")
    ident = verify_provider(r["provider"])
    intent = {"budget": r["budget"], "token": r["token"], "allowed_provider_ids": []}
    policy = evaluate(intent, r["provider"], r["expires_at"])
    if not ident["verified"] or not policy["approved"]:
        r["status"] = "BLOCKED_BY_POLICY"
        r["updated_at"] = now()
        save_purchase(r)
        raise HTTPException(403, "Policy revalidation failed")
    r["status"] = "ESCROW_LOCKED_DEMO"
    r["settlement"] = {"mode": "DEMO_LEDGER", "reference": "DEMO-" + pid[:8].upper(), "on_chain": False}
    r["updated_at"] = now()
    save_purchase(r)
    record("ESCROW_LOCKED_DEMO", pid, "Demo ledger escrow locked; no blockchain transaction sent")
    return r

def delivery(pid, outcome, note=None):
    r = get_purchase(pid)
    if not r:
        raise HTTPException(404, "Purchase not found")
    if r["status"] != "ESCROW_LOCKED_DEMO":
        raise HTTPException(409, "Escrow must be locked before delivery")
    if outcome == "success":
        r["delivery"] = {"status": "DELIVERED", "artifact": r["provider"]["delivery"]["name"], "acceptance": "Demo acceptance criteria passed", "note": note}
        r["status"] = "DELIVERED_AWAITING_RELEASE"
        ev = "DELIVERY_RECEIVED"
    else:
        r["delivery"] = {"status": "FAILED", "artifact": None, "acceptance": "Delivery criteria failed", "note": note}
        r["status"] = "DELIVERY_FAILED_AWAITING_REFUND"
        ev = "DELIVERY_FAILED"
    r["updated_at"] = now()
    save_purchase(r)
    record(ev, pid, note or "Delivery outcome submitted")
    return r

def settle(pid, action):
    r = get_purchase(pid)
    if not r:
        raise HTTPException(404, "Purchase not found")
    if action == "release" and r["status"] == "DELIVERED_AWAITING_RELEASE":
        r["status"] = "SETTLED_DEMO"
        ev = "PAYMENT_RELEASED_DEMO"
    elif action == "refund" and r["status"] == "DELIVERY_FAILED_AWAITING_REFUND":
        r["status"] = "REFUNDED_DEMO"
        ev = "PAYMENT_REFUNDED_DEMO"
    else:
        raise HTTPException(409, "Settlement action invalid for current purchase state")
    r["updated_at"] = now()
    save_purchase(r)
    record(ev, pid, "Demo settlement: " + action + "; no on-chain transfer occurred")
    return r
