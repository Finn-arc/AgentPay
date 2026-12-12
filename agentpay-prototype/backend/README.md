# AgentPay Backend

## Structure
- `app/main.py`: FastAPI app and startup
- `app/api/routes.py`: REST endpoints
- `app/schemas/requests.py`: request validation
- `app/services/agent.py`: structured intent and planning fallback
- `app/services/discovery.py`: provider ranking
- `app/services/identity.py`: seeded demo identity checks
- `app/services/policy.py`: deterministic purchase policy
- `app/services/purchases.py`: purchase state machine
- `app/services/audit.py`: audit trail
- `app/services/catalog.py`: demo provider catalogue
- `app/db/database.py`: SQLite persistence

## Run on Windows
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Open `http://localhost:8000/docs`.

## Demo flow
1. `POST /agent/intent` body: `{"task":"Find a six-month financial market dataset","budget":10,"token":"USDC"}`
2. `POST /agent/plan` with the returned fields (also include `expires_in_hours` and `allowed_provider_ids`).
3. `POST /prepare` body: `{"intent":{...},"provider_id":"dataforge"}`
4. `POST /purchases/{id}/approve` body: `{"approved":true}`
5. `POST /purchases/{id}/delivery` body: `{"outcome":"success","note":"CSV delivered"}`
6. `POST /purchases/{id}/settle` body: `{"action":"release"}`
7. Inspect `GET /purchases/{id}` and `GET /audit`.

## Honest demo boundaries
The seeded identity checks are not cryptographic W3C VC verification. Agent planning uses a deterministic fallback and does not call an LLM. Escrow is a persisted SQLite demo ledger and does not send Sepolia transactions (`on_chain: false`).
