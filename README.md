# RecoverAI: Autonomous Revenue Recovery Agent

A production-grade, AI-powered system built for the Razorpay Hackathon that intelligently and compliantly recovers revenue across **Failed Subscriptions**, **Checkout Abandonment**, and **B2B Receivables**.

Unlike generic retry engines, RecoverAI uses a powerful LLM to **diagnose** the root cause of a failure and **decide** on the perfect recovery action based on customer history, MRR, and B2B/B2C context, all while enforcing strict compliance guardrails.

## 🚀 Key Features

1. **Two-Step Autonomous Reasoning Pipeline**: The AI doesn't just guess. It first *Diagnoses* the failure (e.g. `insufficient_funds`) and then *Decides* the cheapest effective intervention.
2. **Probability of Recovery (PoR) Scoring**: Real-time PoR assignment (0-100%) so you instantly know which revenue is salvageable.
3. **Omnichannel Waterfall Routing**: Intelligently cascades through `Smart Retry` → `WhatsApp` → `SMS` → `Email` → `Hinglish Voice Call` based on customer history.
4. **B2B Receivables Chaser**: Detects Enterprise clients and automatically routes them to professional `Draft Finance Email` or `Escalate to Account Manager` actions—never aggressive consumer SMS.
5. **Auto-Generated e-Mandates**: For expired or blocked cards, the agent generates Razorpay e-Mandate update links (e.g., `https://rzp.io/mandate/xxx`) instead of one-time payment links to fix the recurring issue.
6. **Promise-to-Pay (P2P) Engine**: Natural Language Sentiment Analysis intercepts replies like *"I'll pay on Friday"*, extracts the exact date, and pauses collections automatically.
7. **Hardship Detection (Stopping Rules)**: Instantly halts collections and cancels subscriptions if a user mentions losing their job or extreme frustration.
8. **Dynamic Discounting**: Auto-injects 15% win-back discounts into the message copy for high-value churn risks.
9. **Multi-Layer Compliance Guardrails**: A deterministic layer intercepts the AI to enforce 9 AM - 9 PM contact hours and max touchpoint limits.
10. **Rule-Based Fallback**: Seamlessly falls back to a heuristic engine if the LLM provider goes down, ensuring recovery never stops.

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
