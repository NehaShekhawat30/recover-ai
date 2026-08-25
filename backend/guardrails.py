from datetime import datetime, timedelta
import pytz
from typing import Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func
from models import Customer, Subscription, RecoveryAction

HIGH_VALUE_THRESHOLD = 5000

def _get_local_hour(timezone_str: str) -> int:
    try:
        tz = pytz.timezone(timezone_str)
        return datetime.now(tz).hour
    except pytz.UnknownTimeZoneError:
        return datetime.utcnow().hour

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
        "cooldown_24h": True,
        "value_threshold": subscription.mrr_value <= HIGH_VALUE_THRESHOLD,
        "risk_flag": diagnosis_reason != "risk_flag"
    }
    
    # 1. Opt-out (Immediate Stop)
    if customer.opted_out:
        return False, "stop", checks
        
    # 2. High-value or Risk Flag (Escalate)
    if not checks["value_threshold"] or not checks["risk_flag"]:
        return False, "escalate", checks

    # Check historical actions
    now = datetime.utcnow()
    seven_days_ago = now - timedelta(days=7)
    twenty_four_hours_ago = now - timedelta(hours=24)
    
    recent_actions = session.query(RecoveryAction).filter(
        RecoveryAction.subscription_id == subscription.id,
        RecoveryAction.timestamp >= seven_days_ago
    ).all()
    
    # 3. Max 3 attempts in 7 days
    if len(recent_actions) >= 3:
        checks["max_3_attempts_7d"] = False
        return False, "escalate", checks
        
    # 4. 24 hour cooldown for contact (nudge, voice_call)
    contact_actions = [a for a in recent_actions if a.action_type in ['nudge', 'whatsapp_nudge', 'sms_nudge', 'email_nudge', 'voice_call'] and a.timestamp >= twenty_four_hours_ago]
    if proposed_action in ['nudge', 'whatsapp_nudge', 'sms_nudge', 'email_nudge', 'voice_call'] and len(contact_actions) > 0:
        checks["cooldown_24h"] = False
        return False, "smart_retry", checks # Fallback to silent retry
        
    # 5. Contact Time Window (9am - 9pm)
    if proposed_action in ['nudge', 'whatsapp_nudge', 'sms_nudge', 'email_nudge', 'voice_call']:
        local_hour = _get_local_hour(customer.timezone)
        if not (9 <= local_hour < 21):
            checks["contact_time_window"] = False
            return False, "smart_retry", checks # Fallback to silent retry
            
    # All checks passed
    return True, proposed_action, checks
