# RecoverAI — AI-Assisted Subscription Recovery

RecoverAI is a portfolio prototype for analysing failed SaaS subscription payments, recommending recovery actions, and recording an auditable decision trail. It combines a FastAPI/SQLAlchemy backend, deterministic recovery guardrails, optional LLM providers, and a Next.js dashboard.

> **Prototype notice:** Use synthetic data and test credentials only. This project is not production-ready for real customer payments or personal data. External payment-link creation and messaging require valid provider credentials and can incur charges.

## Architecture

1. **Ingestion:** FastAPI exposes a Razorpay webhook endpoint. It verifies the Razorpay signature with RAZORPAY_WEBHOOK_SECRET before processing supported failure events.
2. **Diagnosis and decision support:** Anthropic or Gemini can be used when configured; otherwise local rule-based reasoning is used.
3. **Guardrails:** Deterministic checks cover opt-outs, high-value accounts, risk flags, attempt limits, grace periods, channel cooldowns, B2B weekend restrictions, and contact hours.
4. **Actions and audit:** Decisions, inputs, guardrail results, and outcomes are recorded in SQLite. Razorpay payment links and Twilio SMS/WhatsApp dispatch are optional integrations.
5. **Reply simulation:** The dashboard can submit a simulated customer reply for promise-to-pay / hardship analysis.

## Tech stack

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite, Pydantic
- **AI:** Anthropic API / Google Gemini API with rule-based fallback
- **Integrations:** Razorpay, Twilio
- **Frontend:** Next.js, React, TypeScript, Tailwind CSS, Recharts, Framer Motion

## Repository layout

```text
backend/
  api.py                 FastAPI routes and webhook verification
  agent.py               Diagnosis, action selection, audit and integrations
  fallback_reasoning.py  Rule-based fallback logic
  guardrails.py          Deterministic policy checks
  models.py              SQLAlchemy models and SQLite engine
  seed.py                Synthetic demo-data generator
  requirements.txt
  .env.example
frontend/
  src/                   Next.js application
  package.json
  package-lock.json
```

## Run locally

### 1. Backend

Python 3.10+ is recommended.

```bash
cd backend
python -m venv .venv

# Windows PowerShell
.venv\\Scripts\\Activate.ps1

# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
python seed.py
uvicorn api:app --reload
```

The API is available at http://localhost:8000; interactive API documentation is at http://localhost:8000/docs.

**Demo data:** python seed.py appends 80–150 synthetic customers/subscriptions per run. It creates missing tables but does not clear existing records. The database file is backend/recoverai.db when started from the backend directory.

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:3000.

## Environment variables

Copy backend/.env.example to backend/.env. The app can run without external API credentials using rule-based fallback logic.

| Variable | Purpose |
|---|---|
| ANTHROPIC_API_KEY | Optional Anthropic model access |
| GEMINI_API_KEY | Optional Gemini model access |
| RAZORPAY_KEY_ID / RAZORPAY_KEY_SECRET | Optional payment-link creation |
| RAZORPAY_WEBHOOK_SECRET | Required to enable verified Razorpay webhook requests |
| TWILIO_ACCOUNT_SID / TWILIO_AUTH_TOKEN | Optional Twilio messaging |
| TWILIO_FROM_NUMBER | Configured Twilio sender |
| TEST_PHONE_NUMBER | Recipient used by the current demo dispatch implementation |

Never commit real credentials. The /config endpoint returns only the selected provider name and never returns API keys.

## Main API routes

| Method | Route | Purpose |
|---|---|---|
| GET | /config | Reports active AI provider (without secrets) |
| GET | /metrics | Recovery metrics |
| GET | /feed | Recent audit feed |
| GET | /guardrails/config | Guardrail descriptions |
| GET | /subscriptions/{sub_id}/audit | Subscription audit trail |
| POST | /run-batch | Processes up to 30 eligible demo subscriptions |
| POST | /simulate-reply | Analyses a simulated customer reply |
| POST | /webhook/razorpay | Verifies and accepts supported Razorpay failure events |
| POST | /query | Natural-language query over a database snapshot |

## What is simulated vs. integrated

- The seed script generates synthetic customer, subscription, and payment-attempt records.
- Fallback reasoning and simulated-reply analysis work without provider credentials.
- Razorpay payment-link creation is attempted only when API credentials are configured.
- The current Twilio dispatch path sends SMS/WhatsApp to the configured test recipient; it does not select a real recipient from customer records.
- Email, voice-call, and smart-retry decisions are represented in the decision/audit model; this repository does not implement corresponding live dispatch or payment retry integrations.
- The webhook endpoint rejects requests with HTTP 503 until a webhook secret is configured.

## Security and production limitations

This is a learning/demo project, not a production payment-recovery service. Before production use, add authentication and authorization, rate limiting, strict CORS origins, durable background jobs, idempotent webhook/event handling, verified customer-to-gateway subscription mapping, consent-aware recipient selection, secure secret management, structured monitoring, and comprehensive automated tests. Review all AI-generated actions before enabling financial or customer-facing side effects.

## CI

GitHub Actions checks Python syntax and builds the Next.js frontend on pushes and pull requests.

## License

No license is currently specified. Contact the repository owner before reusing this project.
