import datetime
from django.utils import timezone
from .models import FailedSubscriptionEvent, RecoveryCase, AuditLog, PromiseToPay
from .rules import RulesEngine
from .compliance import ComplianceEngine
from .simulator import Simulator

import logging

logger = logging.getLogger(__name__)

class RecoveryPipeline:
    @staticmethod
    def process_event(event: FailedSubscriptionEvent, simulated_date=None):
        """Processes a single failed subscription event end-to-end."""
        # Idempotency check
        if event.status != 'pending':
            return None

        # 1. Detect / Find Case
        logger.info(f"[Detect] Processing FailedSubscriptionEvent for {event.customer_id} | Amount: ₹{event.amount}")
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
            
        logger.info(f"[Diagnose] Classified failure as: {diagnosed_category}")

        # 3. Decide (Base Policy)
        base_action = RulesEngine.get_base_action(diagnosed_category, case)
        logger.debug(f"[Decide] Base policy recommendation: {base_action}")

        # 4. Decide (Compliance Check)
        final_action, compliance_reasoning = ComplianceEngine.evaluate(
            base_action, event, case, simulated_date
        )
        
        if final_action != base_action:
            logger.warning(f"[Compliance] Blocked/Modified! Reason: {compliance_reasoning} -> New Action: {final_action}")
        else:
            logger.debug(f"[Compliance] Action passed compliance checks.")

        # Update case counters based on the action taken
        if final_action in ["schedule_nach_retry", "retry_now", "delay_nach_presentation", "retry_later"]:
            case.retry_count += 1
        elif final_action in ["request_customer_afa_approval"]:
            case.contact_count += 1

        # 5. Act (Simulator)
        outcome = Simulator.simulate_action_outcome(final_action, diagnosed_category)
        logger.info(f"[Act] Executed '{final_action}'. Outcome: {outcome}")
        
        amount_recovered = None
        if outcome == 'success':
            amount_recovered = event.amount
            case.status = 'recovered'
        elif final_action in ["stop_pursuing", "escalate_to_manual"]:
            case.status = 'closed_unrecovered'
            
        if final_action == "request_promise_to_pay":
            # If we don't already have a pending promise for this case
            if not PromiseToPay.objects.filter(case=case, status='pending').exists():
                PromiseToPay.objects.create(
                    case=case,
                    promised_date=event.timestamp.date() + datetime.timedelta(days=3),
                    promised_amount=event.amount
                )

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

    @staticmethod
    def process_checkout_event(event, simulated_date=None):
        """Processes a checkout abandonment event."""
        from .models import CheckoutAbandonmentEvent
        
        if event.status != 'pending':
            return None

        # 1. Detect / Find Case
        # For checkout, if anonymous, use session_id
        case_customer_id = event.customer_id if event.customer_id else f"anon_{event.session_id}"
        logger.info(f"[Detect] Processing CheckoutAbandonment for {case_customer_id} | Amount: ₹{event.cart_amount}")
        
        case, created = RecoveryCase.objects.get_or_create(
            customer_id=case_customer_id,
            defaults={'status': 'open'}
        )
        
        if case.status != 'open':
            event.status = 'ignored'
            event.save()
            return None

        # 2. Diagnose
        diagnosed_category = RulesEngine.diagnose_checkout(event)
        logger.info(f"[Diagnose] Classified checkout drop as: {diagnosed_category}")

        # 3. Decide (Base Policy)
        base_action = RulesEngine.get_checkout_action(diagnosed_category, case)
        logger.debug(f"[Decide] Base policy recommendation: {base_action}")

        # 4. Decide (Compliance Check)
        final_action, compliance_reasoning = ComplianceEngine.evaluate(
            base_action, event, case, simulated_date
        )
        
        if final_action != base_action:
            logger.warning(f"[Compliance] Blocked/Modified! Reason: {compliance_reasoning} -> New Action: {final_action}")
        else:
            logger.debug(f"[Compliance] Action passed compliance checks.")

        # Update case counters based on the action taken
        if final_action in ["send_discount_nudge", "send_cart_recovery_link", "send_reminder_email"]:
            case.contact_count += 1

        # 5. Act (Simulator)
        outcome = Simulator.simulate_action_outcome(final_action, diagnosed_category)
        logger.info(f"[Act] Executed '{final_action}'. Outcome: {outcome}")
        
        amount_recovered = None
        if outcome == 'success':
            amount_recovered = event.cart_amount
            case.status = 'recovered'
        elif final_action in ["stop_pursuing", "escalate_to_manual"]:
            case.status = 'closed_unrecovered'

        case.save()

        # 6. Track
        AuditLog.objects.create(
            case=case,
            checkout_event=event,
            pipeline_step='act_checkout',
            diagnosed_category=diagnosed_category,
            action_taken=final_action,
            reasoning={"compliance_note": compliance_reasoning, "base_action": base_action},
            outcome=outcome,
            amount_recovered=amount_recovered
        )
        
        event.status = 'processed'
        event.save()
        
        return case

    @staticmethod
    def process_b2b_invoice(invoice, simulated_date=None):
        """Processes a B2B invoice event."""
        if invoice.status != 'pending':
            return None

        # 1. Detect / Find Case
        logger.info(f"[Detect] Processing B2B Invoice for {invoice.business_id} | Amount: ₹{invoice.amount}")
        case, created = RecoveryCase.objects.get_or_create(
            customer_id=invoice.business_id,
            defaults={'status': 'open'}
        )
        
        if case.status != 'open':
            invoice.status = 'ignored'
            invoice.save()
            return None

        # 2. Diagnose
        diagnosed_category = RulesEngine.diagnose_b2b(invoice, simulated_date)
        logger.info(f"[Diagnose] Classified B2B risk as: {diagnosed_category}")

        # 3. Decide (Base Policy)
        base_action = RulesEngine.get_b2b_action(diagnosed_category, case)
        logger.debug(f"[Decide] Base policy recommendation: {base_action}")

        # 4. Decide (Compliance Check)
        final_action, compliance_reasoning = ComplianceEngine.evaluate_b2b(
            base_action, invoice, case, simulated_date
        )
        
        if final_action != base_action:
            logger.warning(f"[Compliance] Blocked/Modified! Reason: {compliance_reasoning} -> New Action: {final_action}")
        else:
            logger.debug(f"[Compliance] Action passed compliance checks.")

        # Update case counters based on the action taken
        if final_action in ["send_dunning_email", "schedule_executive_call", "send_legal_notice"]:
            case.contact_count += 1
        elif final_action in ["delay_legal_notice"]:
            case.retry_count += 1

        # 5. Act (Simulator)
        outcome = Simulator.simulate_action_outcome(final_action, diagnosed_category)
        logger.info(f"[Act] Executed '{final_action}'. Outcome: {outcome}")
        
        amount_recovered = None
        if outcome == 'success':
            amount_recovered = invoice.amount
            case.status = 'recovered'
        elif final_action in ["stop_pursuing", "escalate_to_manual"]:
            case.status = 'closed_unrecovered'

        case.save()

        # 6. Track
        AuditLog.objects.create(
            case=case,
            b2b_invoice=invoice,
            pipeline_step='act_b2b',
            diagnosed_category=diagnosed_category,
            action_taken=final_action,
            reasoning={"compliance_note": compliance_reasoning, "base_action": base_action},
            outcome=outcome,
            amount_recovered=amount_recovered
        )
        
        invoice.status = 'processed'
        invoice.save()
        
        return case
