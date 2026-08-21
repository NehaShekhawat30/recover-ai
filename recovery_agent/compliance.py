import datetime

class ComplianceEngine:
    @staticmethod
    def evaluate(action, event, case, simulated_date=None):
        """
        Evaluates the base action against compliance rules.
        Returns (final_action, reasoning)
        """
        if simulated_date is None:
            simulated_date = event.timestamp.date()

        # Rule 1: RBI e-Mandate Limit (> ₹15,000 requires AFA)
        # Citation: RBI circular on processing of e-mandate on cards for recurring transactions
        if action in ["schedule_nach_retry", "retry_now", "retry_later"]:
            if event.amount > 15000:
                return "request_customer_afa_approval", "Overridden due to RBI >15k mandate limit (AFA required)"

        # Rule 2: Contact Fatigue
        if action == "request_customer_afa_approval":
            if case.contact_count >= 2:
                # If we can't contact them anymore, we must stop pursuing to prevent spam
                return "stop_pursuing", "Contact frequency limit reached (Max 2)"

        # Rule 3: NACH Timing (Cannot schedule on weekends)
        if action == "schedule_nach_retry":
            # For simulation, just check if the date is a weekend
            if simulated_date.weekday() >= 5: # 5=Saturday, 6=Sunday
                return "delay_nach_presentation", "NACH barred on non-working days (weekend)"

        return action, "Base policy applied cleanly"
