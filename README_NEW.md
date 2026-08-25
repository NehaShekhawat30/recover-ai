# RecoverAI: Autonomous Failed-Subscription Recovery Agent

**Track:** AI Revenue Recovery / AI Growth & Agentic Commerce  
**Pitch:** An AI agent that watches recurring-payment failures, deduces the root cause, picks the cheapest effective way to win the customer back, executes it within strict guardrails, and proves every financial decision via an immutable audit trail.

---

## 🛑 The Problem: AI with Money is Dangerous
Most AI commerce agents are dangerous because they hallucinate with merchants' money. They are built as "do-everything" chatbots that lack financial boundaries. When recovering revenue, merchants don't want a conversational shopping cart; they want **predictability, compliance, and measured outcomes.**

## 💡 Our Solution: The Bar
We built RecoverAI specifically to pass "The Bar" for enterprise fintech: **Every money action is explainable, bounded, and gated.** 

Instead of an unbounded LLM, RecoverAI is a hardened agentic pipeline:
1. **Detect & Diagnose:** Reads raw payment degradation codes (e.g. `do_not_honor`) and classifies the root cause (e.g. `bank_decline`).
2. **Decide:** Dynamically orchestrates the cheapest effective intervention (Silent Smart Retry → SMS Nudge → Hinglish AI Voice Call → Human Escalation).
3. **Promise-to-Pay Tracker:** When users promise to pay on a future date, the agent seamlessly hands the data back to our schema (`PromiseToPay` table) to follow up strictly on their timeline.
4. **Guardrails (The Final Authority):** Before any action fires, a hardcoded Python layer intercepts the LLM to enforce compliance.
5. **Audit Trail:** Every autonomous action is logged to a relational database, exposing exactly *why* a decision was made and *which* guardrails it passed.

---

## 🏗️ Architecture

RecoverAI is built on the same agentic pattern as Razorpay's Agent Studio—using a Python backend and the Anthropic/Gemini reasoning layer.

### Tech Stack
- **Backend:** Python, FastAPI, SQLAlchemy (SQLite)
- **Reasoning Layer:** Google Gemini (gemini-3.6-flash) / Anthropic Claude (claude-sonnet-5, claude-haiku-4-5-20251001)
- **Frontend:** Next.js (App Router), Tailwind CSS, Framer Motion
- **Guardrail Engine:** Native Python `guardrails.py` interceptor

### 🛡️ Hardcoded Guardrails
No matter what the LLM hallucinates, these rules cannot be bypassed:
- **Timezone Bounds:** Contact is strictly limited to 9 AM - 9 PM in the customer's local time (using `pytz`).
- **Spam Prevention:** Maximum of 3 attempts per 7 days. 24-hour mandatory cooldowns.
- **Opt-out Stops:** Immediate hard-stop if a customer has opted out.
- **Value Escalations:** Any subscription > ₹5,000 MRR is forcibly removed from autonomous action and escalated to a human.

### 🔌 Resilient Fallback Engine
If the live LLM API goes down, times out, or rate-limits, the batch *does not crash*. The backend dynamically catches the failure, logs the outage, and instantly degrades to `fallback_reasoning.py`—a deterministic rule-based heuristic tree that ensures 100% uptime for revenue recovery.

---

## 🚀 Running the Demo Locally

### 1. Start the Backend
```bash
cd backend
python -m venv venv

# Windows
.\venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt

# Important: Add your API keys to .env
# GEMINI_API_KEY=your_key_here
# ANTHROPIC_API_KEY=your_key_here

# Seed the database with 100+ synthetic failing subscriptions
python seed.py

# Start FastAPI
uvicorn api:app --reload
```

### 2. Start the Frontend Dashboard
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` in your browser. Click **"Run Batch Recovery"** and watch the agent churn through the database, enforce guardrails, and track recovered revenue in real-time. Use the **Ask the Agent** box to query the live SQLite database in natural language!
