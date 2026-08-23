import random
from django.core.management.base import BaseCommand
from django.utils import timezone
from recovery_agent.models import PromiseToPay, AuditLog
from recovery_agent.rules import RulesEngine

class Command(BaseCommand):
    help = 'Evaluates promises to pay that have reached or passed their promised_date'

    def handle(self, *args, **options):
        today = timezone.now().date()
        pending_promises = PromiseToPay.objects.filter(status='pending', promised_date__lte=today)

        if not pending_promises.exists():
            self.stdout.write("No pending promises due for evaluation.")
            return

        self.stdout.write(f"Evaluating {pending_promises.count()} pending promises...")

        kept_count = 0
        broken_count = 0

        for promise in pending_promises:
            # Simulate outcome (60% chance kept)
            is_kept = random.random() < 0.60
            case = promise.case

            if is_kept:
                promise.status = 'kept'
                promise.save()
                
                # Mark case as recovered
                case.status = 'recovered'
                case.save()

                # Log success
                AuditLog.objects.create(
                    case=case,
                    pipeline_step='evaluate_promise',
                    diagnosed_category='promise_kept',
                    action_taken='record_payment',
                    reasoning={"note": f"Promise of Rs {promise.promised_amount} kept on {today}."},
                    outcome='success',
                    amount_recovered=promise.promised_amount
                )
                kept_count += 1
            else:
                promise.status = 'broken'
                promise.save()

                # Log failure
                AuditLog.objects.create(
                    case=case,
                    pipeline_step='evaluate_promise',
                    diagnosed_category='broken_promise',
                    action_taken='mark_broken_promise',
                    reasoning={"note": f"Promise of Rs {promise.promised_amount} broken on {today}."},
                    outcome='broken'
                )
                
                # Route back into decide step (since rules.py handles broken promises by escalating)
                action = RulesEngine.get_base_action('broken_promise', case)
                
                # The rule will escalate to manual
                case.status = 'closed_unrecovered'
                case.save()
                
                AuditLog.objects.create(
                    case=case,
                    pipeline_step='act',
                    diagnosed_category='broken_promise',
                    action_taken=action,
                    reasoning={"note": "Escalated due to broken promise"},
                    outcome='stopped'
                )
                
                broken_count += 1

        self.stdout.write(self.style.SUCCESS(f"Evaluation complete. Kept: {kept_count}, Broken: {broken_count}"))
