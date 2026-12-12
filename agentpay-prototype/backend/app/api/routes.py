from fastapi import APIRouter, HTTPException, Query
from app.schemas.requests import (
    PurchaseIntent, PreparePurchase, ApprovalDecision,
    DeliverySubmission, SettlementRequest,
)
from app.services.catalog import PROVIDERS
from app.services.discovery import discover
from app.services.agent import create_intent, plan
from app.services.purchases import prepare, approve, delivery, settle
from app.services.audit import events
from app.db.database import get_purchase, list_purchases

r = APIRouter()

@r.get("/health")
def health():
    return {
        "status": "ok",
        "service": "AgentPay API",
        "persistence": "sqlite",
        "mode": "demo",
        "blockchain": {"network": "Ethereum Sepolia", "on_chain": False},
    }

@r.get("/providers")
def providers():
    return PROVIDERS

@r.post("/agent/intent")
def intent(payload: dict):
    task = str(payload.get("task", "")).strip()
    budget = payload.get("budget")
    token = str(payload.get("token", "USDC"))
    if len(task) < 8 or not isinstance(budget, (int, float)) or budget <= 0:
        raise HTTPException(422, "Provide task (8+ chars) and positive budget")
    if token != "USDC":
        raise HTTPException(422, "MVP supports USDC only")
    return create_intent(task, budget, token)

@r.post("/agent/plan")
def agent_plan(i: PurchaseIntent):
    return plan(i.model_dump())

@r.post("/discover")
def discovery(i: PurchaseIntent):
    return {
        "task": i.task,
        "budget": i.budget,
        "token": i.token,
        "offers": discover(i.task, i.budget, i.allowed_provider_ids),
        "ranking_mode": "deterministic fallback",
    }

@r.post("/prepare")
def prepare_route(p: PreparePurchase):
    return prepare(p.intent.model_dump(), p.provider_id)

@r.post("/purchases/{pid}/approve")
def approve_route(pid: str, d: ApprovalDecision):
    return approve(pid, d.approved)

@r.post("/purchases/{pid}/delivery")
def delivery_route(pid: str, d: DeliverySubmission):
    return delivery(pid, d.outcome, d.note)

@r.post("/purchases/{pid}/settle")
def settle_route(pid: str, s: SettlementRequest):
    return settle(pid, s.action)

@r.get("/purchases")
def purchases():
    return list_purchases()

@r.get("/purchases/{pid}")
def purchase(pid: str):
    p = get_purchase(pid)
    if not p:
        raise HTTPException(404, "Purchase not found")
    return p

@r.get("/audit")
def audit(limit: int = Query(50, ge=1, le=200)):
    return events(limit)
