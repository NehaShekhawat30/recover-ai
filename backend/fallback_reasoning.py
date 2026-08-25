import random

def fallback_diagnose(gateway_reason: str, decline_code: str) -> dict:
    """
    Deterministic rule-based fallback for diagnosing payment failures.
    """
    reason_lower = gateway_reason.lower() if gateway_reason else ""
    code_lower = decline_code.lower() if decline_code else ""
    
    combined = reason_lower + " " + code_lower
    
    root_cause = "other"
    
    por_score = 50
    if "insufficient" in combined or "balance" in combined or "credit" in combined:
        root_cause = "insufficient_funds"
        por_score = 85
    elif "expired" in combined:
        root_cause = "expired_card"
        por_score = 40
    elif "stolen" in combined or "lost" in combined or "blocked" in combined:
        root_cause = "blocked_card"
        por_score = 10
    elif "fraud" in combined or "risk" in combined:
        root_cause = "risk_flag"
        por_score = 0
    elif "network" in combined or "honor" in combined:
        root_cause = "bank_decline"
        por_score = 75
        
    return {
        "root_cause": root_cause,
        "confidence": 1.0,
        "por_score": por_score,
        "decision_source": "fallback_heuristic"
    }

def fallback_decide(diagnosis: str, customer_history: str, plan: str, mrr: float, customer_type: str = "B2C") -> dict:
    """
    Deterministic rule-based fallback for deciding the recovery action.
    """
    action = "escalate"
    rationale = ""
    message_copy = None
    retry_time = None
    discount_offered = False
    
    # Mock Omnichannel logic based on history string
    nudge_channel = "whatsapp_nudge"
    if "whatsapp_nudge" in customer_history:
        nudge_channel = "sms_nudge"
    if "sms_nudge" in customer_history:
        nudge_channel = "email_nudge"
        
    if customer_type == "B2B":
        if diagnosis == "risk_flag" or diagnosis in ["expired_card", "blocked_card"]:
            action = "escalate_to_am"
            rationale = "B2B client with hard decline/risk. Escalating to Account Manager."
        else:
            action = "draft_finance_email"
            message_copy = "Subject: Action Required: Payment Failed\nHi Finance Team, your recent payment failed. Please update your mandate: https://rzp.io/mandate/b2b123"
            rationale = "B2B soft decline. Drafting polite email to Accounts Payable."
            
    else:
        if diagnosis == "risk_flag":
            action = "escalate"
            rationale = "Immediate escalation due to suspected fraud/risk block."
        elif diagnosis == "insufficient_funds":
            if "Pro" in plan:
                action = "offer_plan_change"
                message_copy = "We noticed your payment failed. If you'd like a more affordable option, consider switching to our Basic plan: https://rzp.io/downgrade"
                rationale = "Pro plan with insufficient funds, proactively offering a downgrade alternative."
            elif "Basic" in plan:
                action = "smart_retry"
                retry_time = "Tomorrow 10:00 AM"
                rationale = "Low value plan with insufficient funds, attempting smart retry."
            else:
                action = nudge_channel
                message_copy = "Hi there, it looks like your recent payment failed. Please update your payment method: https://rzp.io/i/mock123"
                rationale = f"High value plan with insufficient funds, sending personalized {nudge_channel.split('_')[0]} nudge."
        elif diagnosis in ["expired_card", "blocked_card"]:
            action = nudge_channel
            message_copy = "Hi there, your card appears to be expired or blocked. Please update your payment method: https://rzp.io/mandate/mock456"
            rationale = f"Hard decline requires customer action, sending {nudge_channel.split('_')[0]} nudge with e-Mandate link to update card."
        elif diagnosis == "bank_decline":
            action = "smart_retry"
            retry_time = "Later today 02:00 PM"
            rationale = "Bank server decline is likely temporary, scheduling smart retry."
        else:
            action = "escalate"
            rationale = "Unknown error, escalating to human review."
            
        # Example logic to trigger voice call if high value + history
        if "No successful" in customer_history and mrr > 1000 and action in ["whatsapp_nudge", "sms_nudge", "email_nudge"]:
            action = "voice_call"
            message_copy = "Namaste! This is from support. Aapka recent payment fail ho gaya hai. Please pay via https://rzp.io/i/voice. Thank you!"
            rationale = "High MRR with poor history, escalating to Hinglish voice call."
        
    # Dynamic Discounting
    if mrr > 1000 and "Recent Actions" in customer_history:
        discount_offered = True
        if message_copy:
            message_copy += " Use code WINBACK15 for 15% off!"
        rationale += " Included 15% win-back discount."

    return {
        "action": action,
        "retry_time": retry_time,
        "message_copy": message_copy,
        "discount_offered": discount_offered,
        "rationale": rationale,
        "decision_source": "fallback_heuristic"
    }
