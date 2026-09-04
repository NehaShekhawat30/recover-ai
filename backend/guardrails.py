from datetime import datetime, timedelta
import pytz
from typing import Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func
from models import Customer, Subscription, RecoveryAction, PaymentAttempt

HIGH_VALUE_THRESHOLD = 5000

GUARDRAIL_DEFINITIONS = [
    {
        "name": "Opt-out (Immediate Stop)",
        "description": "If the customer has explicitly opted out of communications, all recovery actions are blocked."
    },
    {
        "name": "High-Value / Risk Flag (Escalate)",
        "description": f"If the subscription MRR > ₹{HIGH_VALUE_THRESHOLD} or the account has a risk flag, standard actions are bypassed for immediate escalation."
    },
    {
        "name": "Max 3 Attempts in 7 Days",
        "description": "Restricts automated actions to a maximum of 3 recovery attempts within any rolling 7-day window."
    },
    {
        "name": "Grace Period (3 Days)",
        "description": "Mandatory 3-day wait starting from the first failed payment attempt before reaching out to the customer."
    },
    {
        "name": "Weekend Blocker (B2B Only)",
        "description": "Prevents contact actions on weekends (Saturday or Sunday) for B2B customers, based on local time."
    },
    {
        "name": "Channel-Specific Cooldowns",
        "description": "Enforces minimum time gaps (e.g. 48h for email, 5 days for SMS/WhatsApp) before reusing the same communication channel."
    },
    {
        "name": "Contact Time Window",
        "description": "Restricts all contact actions so they only occur between 9:00 AM and 9:00 PM according to the customer's local timezone."
    }
]

def _get_local_time(timezone_str: str) -> datetime:
    try:
        tz = pytz.timezone(timezone_str)
        return datetime.now(tz)
    except pytz.UnknownTimeZoneError:
        return datetime.utcnow()

def check_guardrails(session: Session, subscription_id: str, proposed_action: str, diagnosis_reason: str) -> Tuple[bool, str, Dict[str, bool]]:
    """
    Checks all hard guardrails before an action is executed.
    Returns:
        (is_allowed, final_action, check_results)
    final_action may be changed to 'escalate' or 'smart_retry' (if contact blocked by time).
    """
    subscription = session.query(Subscription).filter_by(id=subscription_id).first()
    if not subscription:
        return False, "escalate", {"valid_subscription": False}
        
    customer = subscription.customer
    
    checks = {
        "opted_out": not customer.opted_out,
        "max_3_attempts_7d": True,
        "contact_time_window": True,
        "weekend_blocker": True,
        "grace_period": True,
        "channel_cooldown": True,
        "value_threshold": subscription.mrr_value <= HIGH_VALUE_THRESHOLD,
        "risk_flag": diagnosis_reason != "risk_flag"
    }
    
    # 1. Opt-out (Immediate Stop)
    if customer.opted_out:
        return False, "stop", checks
        
    # 2. High-value or Risk Flag (Escalate)
    if not checks["value_threshold"] or not checks["risk_flag"]:
        return False, "escalate", checks

    now = datetime.utcnow()
    seven_days_ago = now - timedelta(days=7)
    
    recent_actions = session.query(RecoveryAction).filter(
        RecoveryAction.subscription_id == subscription.id,
        RecoveryAction.timestamp >= seven_days_ago
    ).all()
    
    # 3. Max 3 attempts in 7 days
    if len(recent_actions) >= 3:
        checks["max_3_attempts_7d"] = False
        return False, "escalate", checks

    contact_actions = ['nudge', 'whatsapp_nudge', 'sms_nudge', 'email_nudge', 'voice_call']
    
    if proposed_action in contact_actions:
        # 4. Grace Period (3 days from first failed attempt)
        first_failure = session.query(PaymentAttempt).filter_by(
            subscription_id=subscription.id, result="failed"
        ).order_by(PaymentAttempt.timestamp.asc()).first()
        
        if first_failure and (now - first_failure.timestamp) < timedelta(days=3):
            checks["grace_period"] = False
            return False, "smart_retry", checks

        local_time = _get_local_time(customer.timezone)
        
        # 5. Weekend Blocker (No Weekends for B2B)
        if customer.customer_type == "B2B" and local_time.weekday() >= 5: # 5=Sat, 6=Sun
            checks["weekend_blocker"] = False
            return False, "smart_retry", checks

        # 6. Channel-Specific Cooldowns
        cooldowns = {
            "email_nudge": timedelta(hours=48),
            "nudge": timedelta(hours=48),
            "sms_nudge": timedelta(days=5),
            "whatsapp_nudge": timedelta(days=5),
            "voice_call": timedelta(days=5)
        }
        cooldown = cooldowns.get(proposed_action, timedelta(hours=24))
        cutoff = now - cooldown
        
        recent_same_channel = [a for a in recent_actions if a.action_type == proposed_action and a.timestamp >= cutoff]
        if len(recent_same_channel) > 0:
            checks["channel_cooldown"] = False
            return False, "smart_retry", checks

        # 7. Contact Time Window (9am - 9pm)
        if not (9 <= local_time.hour < 21):
            checks["contact_time_window"] = False
            return False, "smart_retry", checks
            
    # All checks passed
    return True, proposed_action, checks
