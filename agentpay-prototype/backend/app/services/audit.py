from datetime import datetime, timezone
from uuid import uuid4
from app.db.database import add_audit, list_audit

def record(event, purchase_id, detail):
    add_audit({
        "id": str(uuid4()),
        "event": event,
        "purchase_id": purchase_id,
        "detail": detail,
        "at": datetime.now(timezone.utc).isoformat(),
    })

def events(limit=50):
    return list_audit(limit)
