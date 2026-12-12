from pydantic import BaseModel, Field
from typing import Literal

class PurchaseIntent(BaseModel):
    task: str = Field(min_length=8, max_length=500)
    budget: float = Field(gt=0, le=1000)
    token: Literal["USDC"] = "USDC"
    expires_in_hours: int = Field(default=2, ge=1, le=168)
    allowed_provider_ids: list[str] = Field(default_factory=list)

class PreparePurchase(BaseModel):
    intent: PurchaseIntent
    provider_id: str

class ApprovalDecision(BaseModel):
    approved: bool

class DeliverySubmission(BaseModel):
    outcome: Literal["success", "failure"]
    note: str | None = Field(default=None, max_length=500)

class SettlementRequest(BaseModel):
    action: Literal["release", "refund"]
