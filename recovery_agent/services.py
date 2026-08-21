import datetime
from django.utils import timezone
from .models import FailedSubscriptionEvent, RecoveryCase, AuditLog
from .rules import RulesEngine
from .compliance import ComplianceEngine
from .simulator import Simulator

class RecoveryPipeline:
    @staticmethod
    def process_event(event: FailedSubscriptionEvent, simulated_date=None):
        """Processes a single failed subscription event end-to-end."""
        # Idempotency check
        if event.status != 'pending':
            return None

        # 1. Detect / Find Case
        case, created = RecoveryCase.objects.get_or_create(
            customer_id=event.customer_id,
            defaults={'status': 'open'}
        )
        
        # If the case is already recovered or closed, we might still log it but not act
        if case.status != 'open':
            event.status = 'ignored'
            event.save()
            return None

        # 2. Diagnose
        # Apply Issuer Downtime Heuristic: check if this bank has > 3 failures in the last 15 mins
        time_threshold = event.timestamp - datetime.timedelta(minutes=15)
        recent_failures = FailedSubscriptionEvent.objects.filter(
            bank_name=event.bank_name,
            timestamp__gte=time_threshold,
            status='pending' # or just any failures
        ).count()
        
        if recent_failures > 3 and event.bank_name:
            diagnosed_category = "issuer_downtime"
        else:
            diagnosed_category = RulesEngine.diagnose_category(event)

        # 3. Decide (Base Policy)
        base_action = RulesEngine.get_base_action(diagnosed_category, case)

        # 4. Decide (Compliance Check)
        final_action, compliance_reasoning = ComplianceEngine.evaluate(
            base_action, event, case, simulated_date
        )

        # Update case counters based on the action taken
        if final_action in ["schedule_nach_retry", "retry_now", "delay_nach_presentation", "retry_later"]:
            case.retry_count += 1
        elif final_action in ["request_customer_afa_approval"]:
            case.contact_count += 1

        # 5. Act (Simulator)
        outcome = Simulator.simulate_action_outcome(final_action, diagnosed_category)
        
        amount_recovered = None
        if outcome == 'success':
            amount_recovered = event.amount
            case.status = 'recovered'
        elif final_action in ["stop_pursuing", "escalate_to_manual"]:
            case.status = 'closed_unrecovered'

        case.save()

        # 6. Track
        AuditLog.objects.create(
            case=case,
            event=event,
            pipeline_step='act',
            diagnosed_category=diagnosed_category,
            action_taken=final_action,
            reasoning={"compliance_note": compliance_reasoning, "base_action": base_action},
            outcome=outcome,
            amount_recovered=amount_recovered
        )
        
        event.status = 'processed'
        event.save()
        
        return case
