import datetime

class ComplianceEngine:
    @staticmethod
    def evaluate(action, event, case, simulated_date=None):
        """
        Evaluates the base action against compliance rules.
        Returns (final_action, reasoning)
        """
        if simulated_date is None:
            if hasattr(event, 'timestamp'):
                simulated_date = event.timestamp.date()
            else:
                simulated_date = event.last_activity_at.date()

        # Rule 1: RBI e-Mandate Limit (> ₹15,000 requires AFA)
        # Citation: RBI circular on processing of e-mandate on cards for recurring transactions
        if action in ["schedule_nach_retry", "retry_now", "retry_later"]:
            if event.amount > 15000:
                return "request_customer_afa_approval", "Overridden due to RBI >15k mandate limit (AFA required)"

        # Rule 2: Contact Fatigue
        if action in ["request_customer_afa_approval", "send_discount_nudge", "send_cart_recovery_link", "send_reminder_email"]:
            if case.contact_count >= 2:
                # If we can't contact them anymore, we must stop pursuing to prevent spam
                return "stop_pursuing", "Contact frequency limit reached (Max 2)"

        # Rule 3: NACH Timing (Cannot schedule on weekends)
        if action == "schedule_nach_retry":
            # For simulation, just check if the date is a weekend
            if simulated_date.weekday() >= 5: # 5=Saturday, 6=Sunday
                return "delay_nach_presentation", "NACH barred on non-working days (weekend)"

        return action, "Base policy applied cleanly"

    @staticmethod
    def evaluate_b2b(action, invoice, case, simulated_date=None):
        """
        Evaluates B2B actions against B2B-specific compliance rules.
        """
        import datetime
        from django.utils import timezone
        if simulated_date is None:
            simulated_date = timezone.now().date()
            
        # Rule 1: B2B Contact Fatigue (Higher limits, e.g. 5)
        if action in ["send_dunning_email", "schedule_executive_call", "send_legal_notice"]:
            if case.contact_count >= 5:
                return "stop_pursuing", "B2B Contact frequency limit reached (Max 5)"
                
        # Rule 2: Legal Notice Timing
        if action == "send_legal_notice":
            # Cannot send legal notices on weekends
            if simulated_date.weekday() >= 5:
                return "delay_legal_notice", "Cannot send legal notice on weekends"

        return action, "B2B Base policy applied cleanly"
