# RecoverAI: Autonomous Accounts Receivable for SaaS

Our project, RecoverAI, is an Autonomous, Agentic Accounts Receivable Engine specifically designed for SaaS and Subscription businesses.

## Strategic Differentiation: Subscriptions vs. E-Commerce Carts
Traditional recovery systems focus heavily on **E-Commerce Carts**, handling one-off, B2C transactions (e.g., a customer abandoning a ₹10,000 laptop checkout). RecoverAI shifts the focus entirely to **SaaS and Subscription Lifecycles**.

*   **The Core Metric:** E-commerce recovery saves a single transaction; RecoverAI protects **Customer Lifetime Value (LTV)** and stops **Monthly Recurring Revenue (MRR)** churn.
*   **The Complexity:** Cart abandonment requires simple discount reminders; failed subscription recovery requires complex backend API synchronization, payment gateway failure diagnosis, and professional B2B/B2C contextual handling.

## Core Architecture Breakdown
Here is the technical architecture that makes RecoverAI tick, broken down into five core layers:

### 1. The Trigger Layer (Ingestion)
Instead of waiting for a manual report, the system is designed to react instantly.
*   **Razorpay Webhooks (`api.py`):** The FastAPI backend listens for real-time events like `subscription.charged.failed`. As soon as a payment drops, the webhook catches it and immediately wakes up the AI Agent in the background.

### 2. The AI Engine (`agent.py` - The 'Brain')
When a failed subscription is handed to the AI, it runs a 3-step cognitive loop:
*   **Phase A: Diagnosis:** It uses an LLM (Claude/Gemini) to parse the raw, messy banking error codes (e.g., `insufficient_funds`, `risk_flag`) and assigns a confidence score.
*   **Phase B: Omnichannel Decision:** The AI looks at the customer's context (B2B vs B2C, Pro plan tier, total MRR, and failure history) to calculate the cheapest, most effective recovery action.
    *   *B2C Example:* Send a polite WhatsApp nudge.
    *   *B2B Example:* Draft a professional email to their Accounts Payable department.
*   **Phase C: Content Generation:** The AI dynamically generates the exact message copy tailored to that specific user (even offering a discount if they have high lifetime value).

### 3. The Deterministic Guardrails (`guardrails.py` - The 'Safety Net')
You can never trust an LLM 100% with financial operations. Before taking action, decisions pass through a deterministic guardrail layer.
*   **Format Enforcement:** If the AI hallucinates and tries to send a WhatsApp message to a B2B Enterprise client, the Guardrail blocks it and overrides the action to an Email.
*   **Financial Controls:** If the AI tries to offer an extreme 90% discount, the Guardrail caps it to protect margins.

### 4. The Action & Dispatch Layer
Once the decision is validated, the system interacts with the real world:
*   **Razorpay API:** It generates a real, live Razorpay Payment Link for the exact MRR owed.
*   **Twilio API:** It physically dispatches the AI-generated message (with the live payment link) to the customer via SMS or WhatsApp.

### 5. The Two-Way Sentiment Analyzer (Negotiation)
Unlike simple reminder systems, our AI reads replies and handles human interaction natively:
*   **Promise to Pay:** If a customer replies stating, *"I get paid on Friday"*, the AI extracts the date, logs a "Promise to Pay", and pauses all nudges until Friday.
*   **Plan Downgrade Options:** If they reply, *"It's too expensive"*, the AI detects financial hardship and automatically replies with a link to downgrade to a cheaper Basic plan instead of losing the customer entirely.

## 🛠️ Tech Stack
- **Backend**: FastAPI (Python), SQLite/SQLAlchemy, Asyncio Semaphore for batching.
- **Frontend**: Next.js (React), TailwindCSS, Framer Motion, Lucide Icons.
- **AI**: Anthropic Claude & Google Gemini (Fallback Supported).

## 🚀 Getting Started

### 1. Start the Backend (FastAPI)
```bash
cd backend
python -m venv .venv
# Activate venv: .\.venv\Scripts\Activate.ps1 OR source .venv/bin/activate
pip install -r requirements.txt
python seed.py  # Generates 100+ realistic synthetic B2B/B2C users
uvicorn api:app --reload
```

### 2. Start the Frontend (Next.js)
```bash
cd frontend
npm install
npm run dev
```

Open your browser to `http://localhost:3000` to access the RecoverAI Dashboard!

## 🧪 Testing the Agent
1. Click **"Run Batch Recovery"** to watch the AI orchestrate recovery across 100+ failed subscriptions simultaneously.
2. Hover over any live feed item and click **"Simulate Reply"**.
3. Type *"I'll pay next Friday"* to trigger the **Promise to Pay** tracker.
4. Type *"I lost my job, cancel this"* to trigger the **Hardship Stopping Rule**.
