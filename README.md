# AgentPay

**Autonomous agent-to-agent payments with identity checks, spending policies, and escrow-style settlement.**

AgentPay is a guarded purchasing workflow for AI agents. It lets an agent turn a user's task into a structured intent, discover and compare service-provider offers, verify provider eligibility, run deterministic spending-policy checks, request human approval, and record delivery-conditioned settlement.

> **AI proposes. Identity verifies. Policy authorizes. Smart contracts are intended to settle.**

## Problem

Autonomous agents need a safe way to obtain services from other agents without giving an LLM unrestricted control over funds. AgentPay separates task interpretation from purchase authorization and settlement.

## Workflow

1. **Intent:** convert a user request into a structured task and constraints.
2. **Discovery:** retrieve and rank service-provider offers.
3. **Identity:** check the provider's demo identity and credential status.
4. **Policy:** enforce budget, token, expiry, and allowlist constraints.
5. **Approval:** pause for explicit human approval.
6. **Delivery:** record the delivery outcome and evaluate the demo acceptance condition.
7. **Settlement:** record a release or refund outcome.

## Repository structure

```text
agentpay-prototype/
├── backend/       # FastAPI backend, services, SQLite persistence
├── frontend/      # Next.js interface prototype
├── contracts/     # Solidity escrow contract and Hardhat configuration
├── START_BACKEND.bat
├── START_FRONTEND.bat
└── START_HERE.txt
```

## Run the backend

Requirements: Python 3.10+.

From PowerShell, in the extracted `agentpay-prototype` directory:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open the interactive API documentation at [http://localhost:8000/docs](http://localhost:8000/docs).

You can also use `START_BACKEND.bat` from the project root on Windows.

## Run the frontend

Requirements: Node.js and npm.

```powershell
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Smart contracts

The `contracts/` directory contains a Solidity escrow contract and Hardhat configuration. Treat contract deployment and live chain settlement as integration work unless a deployed address and transaction evidence are provided. Never use real funds with this hackathon prototype.

## Prototype status and limitations

The backend happy-path demo has been exercised through provider discovery, purchase preparation, approval, delivery, and simulated settlement.

- Agent intent handling currently includes deterministic fallback behavior; it is not evidence of a live external LLM integration.
- Provider discovery uses a seeded demo catalog and deterministic ranking.
- Identity checks use demo DID/credential flags; they are not cryptographic W3C Verifiable Credential validation.
- Current purchase and settlement records use a local SQLite demo ledger. The verified lifecycle reports `DEMO_LEDGER` and `on_chain: false`.
- No real funds are moved and no live blockchain settlement is claimed.
- A Solidity contract source is included, but its presence alone does not establish deployment, security audit, or integration with the running backend.

## Security principles

- Never allow the LLM to directly authorize or execute a payment.
- Use deterministic backend policy checks for purchase constraints.
- Keep human approval separate from agent recommendations.
- Verify provider eligibility before purchase preparation.
- Record state transitions for traceability.
- Use test tokens and test networks only during future blockchain integration.

## Roadmap

- Integrate a structured-output LLM for intent extraction and offer interpretation.
- Replace demo identity flags with wallet-signature checks and verifiable-credential validation.
- Connect the backend to audited escrow and spending-policy contracts.
- Add testnet token transfers and on-chain event monitoring.
- Expand negative tests for over-budget offers, untrusted providers, expired policies, and failed delivery.
- Complete and harden the frontend workflow.

## Team

**Neural Ninjas** — Code Relay 5.0, IIT Bhubaneswar.

## Disclaimer

AgentPay is a hackathon prototype for demonstration and experimentation. It is not a production payment system, custody service, or audited smart-contract product.
