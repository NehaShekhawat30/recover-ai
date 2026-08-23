import random

class Simulator:
    @staticmethod
    def simulate_action_outcome(action, category):
        """
        Probabilistically determines if a recovery action succeeded.
        Returns: 'success', 'failure', or 'pending'
        """
        # Terminal states
        if action in ["stop_pursuing", "escalate_to_manual"]:
            return "stopped"

        if action == "delay_nach_presentation":
            # Just kicking the can down the road
            return "pending"
            
        if action == "retry_later":
            # Waiting for issuer downtime to resolve
            return "pending"
            
        if action == "request_promise_to_pay":
            # Requesting a promise puts the action in a pending state
            return "pending"

        # Probabilistic outcomes based on action and category
        if action == "schedule_nach_retry":
            if category == "insufficient_funds":
                # NACH retry for IF has ~40% success rate in reality
                return "success" if random.random() < 0.40 else "failure"
            else:
                return "failure"
                
        if action == "request_customer_afa_approval":
            if category == "afa_limit_breach":
                # Customer might approve it
                return "success" if random.random() < 0.60 else "failure"
            else:
                return "failure"
                
        if action == "retry_now":
            if category == "issuer_downtime":
                # If we retry now, maybe the downtime is over
                return "success" if random.random() < 0.80 else "failure"
            elif category == "insufficient_funds":
                # Instant retry on IF almost always fails
                return "failure"
                
        if action == "send_discount_nudge":
            return "success" if random.random() < 0.15 else "failure"
            
        if action == "send_cart_recovery_link":
            return "success" if random.random() < 0.10 else "failure"
            
        if action == "send_reminder_email":
            return "success" if random.random() < 0.05 else "failure"
            
        if action == "delay_legal_notice":
            return "pending"
            
        if action == "send_dunning_email":
            return "success" if random.random() < 0.20 else "failure"
            
        if action == "schedule_executive_call":
            return "success" if random.random() < 0.40 else "failure"
            
        if action == "send_legal_notice":
            return "success" if random.random() < 0.60 else "failure"

        return "failure"
