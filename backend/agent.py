import os
import json
import asyncio
from datetime import datetime
from dotenv import load_dotenv

from sqlalchemy.orm import Session
from models import engine, Customer, Subscription, PaymentAttempt, RecoveryAction, AuditLog, PromiseToPay
from guardrails import check_guardrails
from fallback_reasoning import fallback_diagnose, fallback_decide

load_dotenv()

ANTHROPIC_KEY = os.getenv("ANTHROPIC_API_KEY")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")

anthropic_client = None
if ANTHROPIC_KEY and ANTHROPIC_KEY != "your_anthropic_api_key_here":
    from anthropic import AsyncAnthropic
    anthropic_client = AsyncAnthropic(api_key=ANTHROPIC_KEY)
    print("Provider selected: Anthropic (Claude)")
elif GEMINI_KEY:
    import google.generativeai as genai
    genai.configure(api_key=GEMINI_KEY)
    print("Provider selected: Google Gemini")
else:
    print("No live LLM key configured. Running on Rule-Based Fallback.")

async def diagnose_failure(gateway_reason: str, decline_code: str) -> dict:
    prompt = f"""
    You are an AI payment recovery diagnostic agent.
    Given the following payment failure details, classify the root cause, provide a confidence score (0.0 to 1.0), and calculate a Probability of Recovery (PoR) score (0-100).
    Categories: 'insufficient_funds', 'expired_card', 'blocked_card', 'bank_decline', 'risk_flag', 'other'.
    
    Gateway Reason: {gateway_reason}
    Decline Code: {decline_code}
    
    Output JSON ONLY in this format:
    {{"root_cause": "category", "confidence": 0.95, "por_score": 85}}
    """
    
    if anthropic_client:
        try:
            response = await anthropic_client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=150,
                messages=[{"role": "user", "content": prompt}]
            )
            res = json.loads(response.content[0].text)
            res["decision_source"] = "claude"
            return res
        except Exception as e:
            print(f"Anthropic API failed during diagnose: {e}")
            return fallback_diagnose(gateway_reason, decline_code)
            
    elif GEMINI_KEY:
        try:
            import google.generativeai as genai
            model = genai.GenerativeModel('gemini-3.6-flash', generation_config={"response_mime_type": "application/json"})
            response = await asyncio.to_thread(model.generate_content, prompt)
            res = json.loads(response.text)
            res["decision_source"] = "gemini"
            return res
        except Exception as e:
            print(f"Gemini API failed during diagnose: {e}")
            return fallback_diagnose(gateway_reason, decline_code)
            
    else:
        return fallback_diagnose(gateway_reason, decline_code)

async def decide_action(diagnosis: str, customer_history: str, plan: str, mrr: float, customer_type: str) -> dict:
    prompt = f"""
    You are an AI payment recovery decision agent.
    Decide the cheapest effective intervention to recover this subscription.
    
    Diagnosis: {diagnosis}
    Customer Type: {customer_type} | Plan: {plan} | MRR: {mrr}
    Customer History: {customer_history}
    
    Actions in escalating cost: 
    1. 'smart_retry' (silent retry at predicted optimal time)
    2. 'whatsapp_nudge' (WhatsApp message with payment link)
    3. 'sms_nudge' (SMS message with payment link)
    4. 'email_nudge' (Email message with payment link)
    5. 'voice_call' (Hinglish AI voice call script)
    6. 'draft_finance_email' (Draft professional email to Accounts Payable)
    7. 'escalate_to_am' (Escalate to human Account Manager)
    8. 'escalate' (Human handoff for B2C)
    9. 'offer_plan_change' (Email suggesting a downgrade or alternative plan)
    
    Rules for Omnichannel Waterfall:
    - If risk_flag, always 'escalate' (or 'escalate_to_am' if B2B).
    - If customer_type is 'B2B', NEVER use 'whatsapp_nudge', 'sms_nudge', or 'voice_call'.
    - For B2B: use 'draft_finance_email' for normal failures, or 'escalate_to_am' for hard declines/risk.
    - If customer_type is 'B2C' and plan is 'Pro' and diagnosis is 'insufficient_funds', use 'offer_plan_change' to proactively suggest a cheaper plan.
    - If customer_type is 'B2C' and plan is 'Basic' and insufficient funds, 'smart_retry' is cheap.
    - If customer_type is 'B2C' and previous actions in customer history show a failed nudge on one channel, pick the next escalated channel (e.g., whatsapp -> sms -> email -> voice_call).
    - Predict the best retry time (e.g. '10:00 AM') if smart_retry.
    
    Rules for Discount & Links:
    - If action is 'offer_plan_change', include a plan downgrade link (e.g. 'https://rzp.io/downgrade').
    - If diagnosis is 'expired_card' or 'blocked_card', always generate a Razorpay e-Mandate update link (e.g. 'https://rzp.io/mandate/Mnd123') in the message_copy.
    - Otherwise, always include a mock payment link (e.g. 'https://rzp.io/i/Xyz123') in the message_copy for nudges.
    - If MRR > 1000 and there are multiple previous failures in the history, offer a 10% or 15% discount in the message to win them back, and set discount_offered to true.
    - Provide message copy (Hinglish if voice_call, polite nudge if others).
    - Provide a one sentence rationale for the audit log.
    
    Output JSON ONLY:
    {{
        "action": "action_type",
        "retry_time": "best time or null",
        "message_copy": "copy or null",
        "discount_offered": false,
        "rationale": "One sentence reasoning"
    }}
    """
    
    if anthropic_client:
        try:
            model_to_use = "claude-sonnet-5" if mrr > 1000 else "claude-haiku-4-5-20251001"
            response = await anthropic_client.messages.create(
                model=model_to_use,
                max_tokens=300,
                messages=[{"role": "user", "content": prompt}]
            )
            res = json.loads(response.content[0].text)
            res["decision_source"] = "claude"
            return res
        except Exception as e:
            print(f"Anthropic API failed during decide: {e}")
            return fallback_decide(diagnosis, customer_history, plan, mrr, customer_type)
            
    elif GEMINI_KEY:
        try:
            import google.generativeai as genai
            model = genai.GenerativeModel('gemini-3.6-flash', generation_config={"response_mime_type": "application/json"})
            response = await asyncio.to_thread(model.generate_content, prompt)
            res = json.loads(response.text)
            res["decision_source"] = "gemini"
            return res
        except Exception as e:
            print(f"Gemini API failed during decide: {e}")
            return fallback_decide(diagnosis, customer_history, plan, mrr, customer_type)
            
    else:
        return fallback_decide(diagnosis, customer_history, plan, mrr, customer_type)

async def process_subscription(subscription_id: str):
    """Processes a single failed subscription."""
    with Session(engine) as session:
        sub = session.query(Subscription).filter_by(id=subscription_id).first()
        if not sub:
            return
            
        # 1. DETECT
        latest_fail = session.query(PaymentAttempt).filter_by(
            subscription_id=sub.id, result="failed"
        ).order_by(PaymentAttempt.timestamp.desc()).first()
        
        if not latest_fail:
            return
            
        # ==========================================
        # LAYER 2: THE AI ENGINE (Phase A: Diagnosis)
        # ==========================================
        diagnosis = await diagnose_failure(latest_fail.gateway_reason, latest_fail.decline_code)
        
        # ==========================================
        # LAYER 2: THE AI ENGINE (Phase B: Omnichannel Decision & Phase C: Content Generation)
        # ==========================================
        successes = session.query(PaymentAttempt).filter_by(
            subscription_id=sub.id, result="success"
        ).order_by(PaymentAttempt.timestamp.desc()).limit(3).all()
        
        past_actions = session.query(RecoveryAction).filter_by(
            subscription_id=sub.id
        ).order_by(RecoveryAction.timestamp.desc()).limit(3).all()
        
        history_parts = []
        if successes:
            history_parts.append("Successes: " + ", ".join([f"{s.timestamp.strftime('%H:%M')}" for s in successes]))
        if past_actions:
            history_parts.append("Recent Actions: " + ", ".join([f"{a.action_type}({a.outcome})" for a in past_actions]))
            
        history_str = " | ".join(history_parts)
        if not history_str:
            history_str = "No successful payment history or recent actions."
            
        decision = await decide_action(diagnosis.get("root_cause", "other"), history_str, sub.customer.plan, sub.mrr_value, sub.customer.customer_type)
        proposed_action = decision.get("action", "escalate")
        rationale = decision.get("rationale", "No rationale provided")
        discount_offered = decision.get("discount_offered", False)
        message_copy = decision.get("message_copy", "")
        
        # Razorpay Link Generation
        razorpay_key = os.getenv("RAZORPAY_KEY_ID")
        razorpay_secret = os.getenv("RAZORPAY_KEY_SECRET")
        if razorpay_key and razorpay_secret and message_copy and "https://rzp.io/" in message_copy:
            try:
                import razorpay
                client = razorpay.Client(auth=(razorpay_key, razorpay_secret))
                amount_in_paise = int(sub.mrr_value * 100)
                link_data = {
                    "amount": amount_in_paise,
                    "currency": "INR",
                    "description": f"Subscription Recovery for {sub.customer.name}",
                    "customer": {
                        "name": sub.customer.name,
                        "email": f"customer_{sub.customer.id}@example.com"
                    },
                    "notify": {"sms": False, "email": False},
                    "reminder_enable": True
                }
                payment_link = client.payment_link.create(link_data)
                real_short_url = payment_link.get("short_url")
                if real_short_url:
                    import re
                    message_copy = re.sub(r'https://rzp\.io/[a-zA-Z0-9/_-]+', real_short_url, message_copy)
                    decision["message_copy"] = message_copy
                    rationale += " [Generated Live Razorpay Link]"
            except Exception as e:
                print(f"Failed to generate live Razorpay Link: {e}")
        
        # Determine final decision source (fallback overrides primary if it was invoked)
        decision_source = decision.get("decision_source", "unknown")
        
        # ==========================================
        # LAYER 3: THE DETERMINISTIC GUARDRAILS (Safety Net)
        # ==========================================
        is_allowed, final_action, check_results = check_guardrails(session, sub.id, proposed_action, diagnosis.get("root_cause", "other"))
        
        if proposed_action != final_action:
            rationale += f" [Guardrail Override: Changed from {proposed_action} to {final_action}]"
            
        # ==========================================
        # LAYER 4: THE ACTION & DISPATCH LAYER (Twilio Dispatch)
        # ==========================================
        if final_action in ["sms_nudge", "whatsapp_nudge"] and message_copy:
            twilio_sid = os.getenv("TWILIO_ACCOUNT_SID")
            twilio_token = os.getenv("TWILIO_AUTH_TOKEN")
            twilio_from = os.getenv("TWILIO_FROM_NUMBER")
            test_phone = os.getenv("TEST_PHONE_NUMBER")
            
            if twilio_sid and twilio_token and twilio_from and test_phone:
                try:
                    from twilio.rest import Client
                    tw_client = Client(twilio_sid, twilio_token)
                    to_number = test_phone
                    from_number = twilio_from
                    
                    if final_action == "whatsapp_nudge":
                        if not to_number.startswith("whatsapp:"):
                            to_number = f"whatsapp:{to_number}"
                        if not from_number.startswith("whatsapp:"):
                            from_number = f"whatsapp:{from_number}"
                            
                    message = tw_client.messages.create(
                        body=message_copy,
                        from_=from_number,
                        to=to_number
                    )
                    rationale += f" [Dispatched via Twilio: {message.sid}]"
                except Exception as e:
                    print(f"Twilio dispatch failed: {e}")
                    rationale += f" [Twilio dispatch failed]"
            
        # 5. LOG (Audit First)
        inputs = {
            "diagnosis": diagnosis,
            "decision": decision,
            "history": history_str
        }
        
        audit = AuditLog(
            subscription_id=sub.id,
            actor="agent",
            action=final_action,
            inputs=json.dumps(inputs),
            decision_rationale=rationale,
            decision_source=decision_source,
            guardrail_checks_passed=json.dumps(check_results)
        )
        session.add(audit)
        
        # 6. ACT
        cost = 0.0
        if final_action == "smart_retry":
            cost = 0.05
        elif final_action in ["whatsapp_nudge", "sms_nudge", "email_nudge", "offer_plan_change"]:
            cost = 0.15
        elif final_action == "draft_finance_email":
            cost = 0.50
        elif final_action == "voice_call":
            cost = 1.50
        elif final_action in ["escalate", "escalate_to_am"]:
            cost = 5.00
            
        outcome = "pending"
        if final_action in ["escalate", "escalate_to_am", "stop"]:
            outcome = "stopped"
            
        action_log = RecoveryAction(
            subscription_id=sub.id,
            action_type=final_action,
            reasoning=rationale,
            outcome=outcome,
            cost_estimate=cost,
            discount_offered=discount_offered
        )
        session.add(action_log)
        
        if final_action == "smart_retry" and diagnosis.get("root_cause") == "insufficient_funds":
            import random
            if random.random() > 0.5:
                action_log.outcome = "recovered"
                sub.status = "active"
                session.add(PaymentAttempt(subscription_id=sub.id, result="success"))
                
        session.commit()
        return action_log.id

async def run_batch_recovery(limit: int = 30):
    with Session(engine) as session:
        subs = session.query(Subscription).filter_by(status="past_due").all()
        pending_subs = []
        for s in subs:
            recent_action = session.query(RecoveryAction).filter_by(subscription_id=s.id).first()
            if not recent_action:
                pending_subs.append(s.id)
                
    pending_subs = pending_subs[:limit]
    
    semaphore = asyncio.Semaphore(5)
    
    async def process_with_semaphore(sub_id):
        async with semaphore:
            await process_subscription(sub_id)
            
    tasks = [process_with_semaphore(sub_id) for sub_id in pending_subs]
    await asyncio.gather(*tasks)
    return len(pending_subs)

async def analyze_sentiment(reply_text: str, subscription_id: str) -> dict:
    """Analyzes a customer reply. If negative/hardship, pauses collection and escalates."""
    prompt = f"""
    You are an AI customer sentiment analyzer for a payment recovery agent.
    Analyze the following customer reply.
    Determine if the sentiment implies financial hardship, severe anger, or a request to stop.
    Also detect if the customer is making a "Promise to Pay" (e.g., "I will pay on Friday", "next week", "tomorrow"). If so, extract the promised date as an ISO date string.
    If the user is complaining about a common issue (e.g. "too expensive", "can't afford it", "don't need all these features"), generate a suggested auto-reply offering a solution like downgrading their plan.
    
    Customer Reply: "{reply_text}"
    
    Output JSON ONLY:
    {{
        "sentiment": "positive|neutral|negative|hardship",
        "requires_escalation": true|false,
        "promise_to_pay_date": "YYYY-MM-DDT00:00:00Z or null",
        "auto_reply": "Suggested reply string or null",
        "reasoning": "Brief explanation"
    }}
    """
    
    # ==========================================
    # LAYER 5: THE TWO-WAY SENTIMENT ANALYZER (Negotiation)
    # ==========================================
    result = {"requires_escalation": False, "sentiment": "neutral", "promise_to_pay_date": None, "auto_reply": None, "reasoning": "Fallback used."}
    
    # Mock rule-based sentiment extraction for fallback
    reply_lower = reply_text.lower()
    if "friday" in reply_lower or "tomorrow" in reply_lower or "next week" in reply_lower or "pay on" in reply_lower or "will pay" in reply_lower or "eek" in reply_lower:
        from datetime import timedelta
        result["promise_to_pay_date"] = (datetime.utcnow() + timedelta(days=3)).isoformat() + "Z"
        result["requires_escalation"] = True
        result["reasoning"] = "Rule-based detected a promise to pay."
    elif "too expensive" in reply_lower or "afford" in reply_lower or "don't need" in reply_lower or "dont need" in reply_lower:
        result["auto_reply"] = "We completely understand. If you're looking for a more affordable option, consider switching to our Basic plan: https://rzp.io/downgrade"
        result["requires_escalation"] = False
        result["reasoning"] = "Rule-based detected a pricing/feature objection, sending auto-reply."
    elif "stop" in reply_lower or "job" in reply_lower or "cancel" in reply_lower or "poor" in reply_lower or "cant pay" in reply_lower or "can't pay" in reply_lower or "close" in reply_lower:
        result["sentiment"] = "hardship"
        result["requires_escalation"] = True
        result["reasoning"] = "Rule-based detected hardship or cancellation request."
        
    if anthropic_client:
        try:
            response = await anthropic_client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=150,
                messages=[{"role": "user", "content": prompt}]
            )
            result = json.loads(response.content[0].text)
        except Exception as e:
            print(f"Anthropic API failed during sentiment analysis: {e}")
    elif GEMINI_KEY:
        try:
            import google.generativeai as genai
            model = genai.GenerativeModel('gemini-3.6-flash', generation_config={"response_mime_type": "application/json"})
            response = await asyncio.to_thread(model.generate_content, prompt)
            result = json.loads(response.text)
        except Exception as e:
            print(f"Gemini API failed during sentiment analysis: {e}")
            
    if result.get("auto_reply"):
        with Session(engine) as session:
            sub = session.query(Subscription).filter_by(id=subscription_id).first()
            if sub:
                audit = AuditLog(
                    subscription_id=sub.id,
                    actor="agent",
                    action="auto_reply_sent",
                    inputs=json.dumps({"reply": reply_text, "analysis": result}),
                    decision_rationale=f"Auto-reply sent: {result['auto_reply']}",
                    decision_source="sentiment_analyzer",
                    guardrail_checks_passed="{}"
                )
                session.add(audit)
                session.commit()
    elif result.get("promise_to_pay_date") or result.get("requires_escalation"):
        with Session(engine) as session:
            sub = session.query(Subscription).filter_by(id=subscription_id).first()
            if sub:
                if result.get("promise_to_pay_date"):
                    try:
                        dt = datetime.fromisoformat(result.get("promise_to_pay_date").replace("Z", "+00:00"))
                        p2p = PromiseToPay(subscription_id=sub.id, promised_date=dt)
                        session.add(p2p)
                        sub.status = "promised"
                        action_type = "promise_to_pay"
                        rationale = f"Customer promised to pay on {dt.date()}. The case has been processed and is now in P2P."
                    except Exception:
                        sub.status = "promised"
                        action_type = "promise_to_pay"
                        rationale = "Customer made a promise to pay. The case has been processed and is now in P2P."
                else:
                    sub.status = "canceled" # or some paused status
                    action_type = "stop"
                    rationale = f"Escalated due to customer reply: {result.get('reasoning')}. The case process has been halted and stopped."
                
                audit = AuditLog(
                    subscription_id=sub.id,
                    actor="human_simulation",
                    action=action_type,
                    inputs=json.dumps({"reply": reply_text, "analysis": result}),
                    decision_rationale=rationale,
                    decision_source="sentiment_analyzer",
                    guardrail_checks_passed="{}"
                )
                session.add(audit)
                session.commit()
    return result
