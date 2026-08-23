class RulesEngine:
    @staticmethod
    def diagnose_category(event):
        """Maps decline codes to reason categories, assuming heuristics haven't already overridden it."""
        mapping = {
            "BAD_REQUEST_ERROR_ACCOUNT_INSUFFICIENT_BALANCE": "insufficient_funds",
            "GATEWAY_ERROR_ISSUER_UNAVAILABLE": "issuer_downtime",
            "BAD_REQUEST_ERROR_PAYMENT_FAILED_DUE_TO_AFA_REQUIRED": "afa_limit_breach",
            "BAD_REQUEST_ERROR_MANDATE_REVOKED": "mandate_cancelled",
        }
        return mapping.get(event.decline_code, "unknown")

    @staticmethod
    def get_base_action(category, case):
        """Returns the base policy action given the category and case state (before compliance checks)."""
        # If the case has a broken promise, immediately escalate
        if case.promisetopay_set.filter(status='broken').exists():
            return "escalate_to_manual"

        if category == "insufficient_funds":
            if case.retry_count < 2:
                return "schedule_nach_retry"
            elif case.retry_count == 2:
                return "request_promise_to_pay"
            return "stop_pursuing"
            
        elif category == "issuer_downtime":
            if case.retry_count < 3:
                return "retry_later"
            return "escalate_to_manual"
            
        elif category == "afa_limit_breach":
            if case.contact_count < 2:
                return "request_customer_afa_approval"
            return "stop_pursuing"
            
        elif category == "mandate_cancelled":
            return "stop_pursuing"
            
        return "stop_pursuing"

    @staticmethod
    def diagnose_checkout(event):
        """Diagnose the reason for checkout abandonment."""
        from .models import CheckoutAbandonmentEvent
        
        if event.customer_id:
            # Check if serial abandoner
            past_abandonments = CheckoutAbandonmentEvent.objects.filter(
                customer_id=event.customer_id
            ).exclude(id=event.id).count()
            if past_abandonments > 1:
                return "serial_abandoner"
                
        if event.cart_amount > 5000:
            return "price_hesitation"
            
        return "distracted"

    @staticmethod
    def get_checkout_action(category, case):
        """Returns the base policy action for checkout abandonment given the category and case state."""
        if category == "price_hesitation":
            return "send_discount_nudge"
        elif category == "distracted":
            return "send_cart_recovery_link"
        elif category == "serial_abandoner":
            return "send_reminder_email"
            
        return "stop_pursuing"

    @staticmethod
    def diagnose_b2b(invoice, simulated_date=None):
        """Diagnose the reason for B2B invoice non-payment."""
        import datetime
        from django.utils import timezone
        
        if simulated_date is None:
            simulated_date = timezone.now().date()
            
        days_overdue = (simulated_date - invoice.due_date).days
        
        if days_overdue > 60:
            return "severe_delay"
        elif invoice.amount > 50000:
            return "high_value_overdue"
        else:
            return "routine_overdue"

    @staticmethod
    def get_b2b_action(category, case):
        """Returns the base policy action for B2B invoices."""
        if category == "severe_delay":
            return "send_legal_notice"
        elif category == "high_value_overdue":
            return "schedule_executive_call"
        elif category == "routine_overdue":
            return "send_dunning_email"
            
        return "stop_pursuing"
