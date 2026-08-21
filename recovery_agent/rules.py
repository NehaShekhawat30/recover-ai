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
        if category == "insufficient_funds":
            if case.retry_count < 2:
                return "schedule_nach_retry"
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
