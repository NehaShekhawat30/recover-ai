from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

from models import engine, Subscription, AuditLog, RecoveryAction, Customer
from agent import run_batch_recovery

# Attempt to load the client just for the NL query box
try:
    from agent import anthropic_client
    client = anthropic_client
except ImportError:
    client = None

app = FastAPI(title="RecoverAI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str

@app.get("/config")
def get_config():
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")

    if anthropic_key and anthropic_key != "your_anthropic_api_key_here":
        provider = "claude"
    elif gemini_key and gemini_key != "your_gemini_api_key_here":
        provider = "gemini"
    else:
        provider = "fallback_heuristic"

    # Never expose provider credentials to the browser.
    return {"provider": provider}

@app.get("/metrics")
def get_metrics():
    with Session(engine) as session:
        at_risk = session.query(func.sum(Subscription.mrr_value)).filter(Subscription.status == "past_due").scalar() or 0
        recovered_actions = session.query(RecoveryAction).filter(RecoveryAction.outcome == "recovered").all()
        recovered_revenue = sum([a.subscription.mrr_value for a in recovered_actions])
        total_actions = session.query(RecoveryAction).count()
        
        return {
            "revenue_at_risk": at_risk,
            "revenue_recovered": recovered_revenue,
            "recovery_rate": (recovered_revenue / at_risk) if at_risk > 0 else 0,
            "actions_taken": total_actions
        }

@app.get("/api/v1/cases/dashboard_stats/")
def get_dashboard_stats():
    with Session(engine) as session:
        subs = session.query(Subscription).join(Customer).all()
        total_b2b = sum(1 for s in subs if s.customer.customer_type == "B2B")
        total_b2c = sum(1 for s in subs if s.customer.customer_type == "B2C")
        
        status_open = session.query(Subscription).filter(Subscription.status == "past_due").count()
        status_recovered = session.query(Subscription).filter(Subscription.status == "active").count()
        
        escalated_actions = session.query(RecoveryAction).filter(RecoveryAction.action_type.in_(["escalate", "escalate_to_am"])).all()
        status_escalated = len(set(a.subscription_id for a in escalated_actions))
        
        status_forwarded_to_p2p = session.query(Subscription).filter(Subscription.status == "promised").count()
        
        stopped_subs = session.query(Subscription).filter(Subscription.status == "canceled").count()
        stop_actions = session.query(RecoveryAction).filter(RecoveryAction.action_type == "stop").all()
        status_stopped = stopped_subs + len(set(a.subscription_id for a in stop_actions))

        from collections import defaultdict
        import calendar
        from models import PaymentAttempt
        
        failed_attempts = session.query(PaymentAttempt).filter_by(result="failed").all()
        recoveries = session.query(RecoveryAction).filter_by(outcome="recovered").all()
        
        trends_at_risk = defaultdict(set)
        for attempt in failed_attempts:
            if attempt.subscription:
                month_key = attempt.timestamp.strftime("%Y-%m")
                trends_at_risk[month_key].add((attempt.subscription_id, attempt.subscription.mrr_value))
                
        trends_recovered = defaultdict(set)
        for rec in recoveries:
            if rec.subscription:
                month_key = rec.timestamp.strftime("%Y-%m")
                trends_recovered[month_key].add((rec.subscription_id, rec.subscription.mrr_value))

        all_months = sorted(set(trends_at_risk.keys()).union(set(trends_recovered.keys())))
        trends_list = []
        for mk in all_months[-6:]:
            y, m = mk.split("-")
            name = f"{calendar.month_abbr[int(m)]} {y}"
            at_risk = sum(val for _, val in trends_at_risk[mk])
            recovered = sum(val for _, val in trends_recovered[mk])
            trends_list.append({"name": name, "atRisk": at_risk, "recovered": recovered})

        return {
            "total_b2b": total_b2b,
            "total_b2c": total_b2c,
            "status_open": status_open,
            "status_recovered": status_recovered,
            "status_escalated": status_escalated,
            "status_forwarded_to_p2p": status_forwarded_to_p2p,
            "status_stopped": status_stopped,
            "trends": trends_list
        }

@app.get("/feed")
def get_feed():
    with Session(engine) as session:
        logs = session.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(50).all()
        feed = []
        for log in logs:
            sub = log.subscription
            feed.append({
                "id": log.id,
                "sub_id": sub.id,
                "customer_name": sub.customer.name,
                "customer_type": sub.customer.customer_type,
                "plan": sub.customer.plan,
                "action": log.action,
                "rationale": log.decision_rationale,
                "decision_source": log.decision_source,
                "timestamp": log.timestamp.isoformat(),
                "inputs": log.inputs,
                "guardrails": log.guardrail_checks_passed
            })
        return feed

@app.get("/guardrails/config")
def get_guardrails_config():
    # Returns the list of active guardrails as defined in guardrails.py
    from guardrails import GUARDRAIL_DEFINITIONS
    return GUARDRAIL_DEFINITIONS

@app.get("/subscriptions/{sub_id}/audit")
def get_audit_trail(sub_id: str):
    with Session(engine) as session:
        logs = session.query(AuditLog).filter_by(subscription_id=sub_id).order_by(AuditLog.timestamp.asc()).all()
        return [{"action": l.action, "rationale": l.decision_rationale, "inputs": l.inputs, "timestamp": l.timestamp.isoformat(), "guardrails": l.guardrail_checks_passed, "decision_source": l.decision_source} for l in logs]

@app.post("/run-batch")
async def trigger_batch(background_tasks: BackgroundTasks):
    processed = await run_batch_recovery(limit=30)
    return {"status": "success", "processed": processed}

class SimulateReplyRequest(BaseModel):
    reply_text: str
    subscription_id: str

@app.post("/simulate-reply")
async def simulate_reply(request: SimulateReplyRequest):
    from agent import analyze_sentiment
    result = await analyze_sentiment(request.reply_text, request.subscription_id)
    return {"status": "success", "analysis": result}

from fastapi import Request, HTTPException
import hmac
import hashlib

@app.post("/webhook/razorpay")
async def razorpay_webhook(request: Request, background_tasks: BackgroundTasks):
    """
    ==========================================
    LAYER 1: THE TRIGGER LAYER (Ingestion)
    ==========================================
    Listens for real-time Razorpay events (e.g., subscription.charged.failed)
    and instantly wakes up the AI Agent.
    """
    secret = os.getenv("RAZORPAY_WEBHOOK_SECRET")
    payload = await request.body()
    
    if not secret:
        raise HTTPException(
            status_code=503,
            detail="Webhook verification is not configured"
        )

    if secret:
        signature = request.headers.get("X-Razorpay-Signature")
        if not signature:
            raise HTTPException(status_code=400, detail="Missing signature")
            
        expected_sig = hmac.new(
            secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        if not hmac.compare_digest(expected_sig, signature):
            raise HTTPException(status_code=400, detail="Invalid signature")

    data = await request.json()
    event = data.get("event")
    
    # We trigger our AI Recovery Agent immediately when a charge fails
    if event in ["subscription.charged.failed", "payment.failed"]:
        # Extract the relevant subscription ID (depending on event type)
        if event == "subscription.charged.failed":
            rzp_sub_id = data.get("payload", {}).get("subscription", {}).get("entity", {}).get("id")
        else:
            rzp_sub_id = data.get("payload", {}).get("payment", {}).get("entity", {}).get("subscription_id")
            
        if rzp_sub_id:
            from agent import process_subscription
            # Run the agent in the background so we can quickly ack the webhook
            background_tasks.add_task(process_subscription, rzp_sub_id)
            
    return {"status": "ok"}

@app.post("/query")
async def natural_language_query(request: QueryRequest):
    with Session(engine) as session:
        total_subs = session.query(Subscription).count()
        failed_subs = session.query(Subscription).filter_by(status="past_due").count()
        actions = session.query(RecoveryAction).all()
        
        context_str = f"Total Subscriptions: {total_subs}\nFailed Subscriptions: {failed_subs}\nActions taken:\n"
        for a in actions:
            context_str += f"- Sub ID: {a.subscription_id}, Action: {a.action_type}, Outcome: {a.outcome}\n"
            
    prompt = f"""
    You are the analytics engine for RecoverAI.
    Answer the user's natural language question based on the following database snapshot.
    Keep the answer concise (1-2 sentences).
    
    Database Snapshot:
    {context_str}
    
    User Question: {request.query}
    """
    
    # Try Anthropic first if available for query, otherwise Gemini, otherwise fallback
    try:
        from agent import anthropic_client, GEMINI_KEY
        if anthropic_client:
            response = await anthropic_client.messages.create(
                model="claude-sonnet-5",
                max_tokens=150,
                messages=[{"role": "user", "content": prompt}]
            )
            return {"answer": response.content[0].text}
        elif GEMINI_KEY:
            import google.generativeai as genai
            import asyncio
            model = genai.GenerativeModel('gemini-3.6-flash')
            response = await asyncio.to_thread(model.generate_content, prompt)
            return {"answer": response.text}
        
        print(f"DEBUG: anthropic_client={bool(anthropic_client)}, GEMINI_KEY={bool(GEMINI_KEY)}", flush=True)
    except Exception as e:
        print(f"NL query failed: {e}")
        # Allow it to fall through to mock fallback responses
        
    # Fallback mock responses for when there's no API key
    query_lower = request.query.lower()
    if "why" in query_lower and "drop" in query_lower:
        mock_answer = "Revenue dropped primarily due to a spike in 'insufficient funds' failures among Pro plan users."
    elif "how many" in query_lower:
        mock_answer = f"I've processed actions for {failed_subs} failed subscriptions so far."
    elif "hello" in query_lower or "hi" in query_lower:
        mock_answer = "Hello! I am the RecoverAI Agent. How can I help you analyze the recovery data?"
    else:
        mock_answer = f"Since I'm running in mock fallback mode without an API key, I can't deeply analyze '{request.query}'. But the system is tracking {failed_subs} failed subscriptions!"
        
    return {"answer": mock_answer}
