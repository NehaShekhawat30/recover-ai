from django.core.management.base import BaseCommand
from django.db.models import Sum
from recovery_agent.models import FailedSubscriptionEvent, RecoveryCase, AuditLog
from recovery_agent.services import RecoveryPipeline

class Command(BaseCommand):
    help = 'Runs the recovery pipeline across all pending failed subscription events'

    def handle(self, *args, **options):
        pending_events = FailedSubscriptionEvent.objects.filter(status='pending').order_by('timestamp')
        
        if not pending_events.exists():
            self.stdout.write(self.style.WARNING("No pending events to process."))
            return

        self.stdout.write(f"Processing {pending_events.count()} pending events...")

        processed_count = 0
        for event in pending_events:
            RecoveryPipeline.process_event(event)
            processed_count += 1

        self.stdout.write(self.style.SUCCESS(f"Successfully processed {processed_count} events."))
        
        # Output summary metrics for the console
        total_at_risk = FailedSubscriptionEvent.objects.aggregate(Sum('amount'))['amount__sum'] or 0.0
        total_recovered = AuditLog.objects.filter(outcome='success').aggregate(Sum('amount_recovered'))['amount_recovered__sum'] or 0.0
        recovery_rate = (total_recovered / total_at_risk * 100) if total_at_risk > 0 else 0.0
        
        self.stdout.write("\n--- RECOVERY METRICS ---")
        self.stdout.write(f"Total at Risk: Rs {total_at_risk:.2f}")
        self.stdout.write(self.style.SUCCESS(f"Total Recovered: Rs {total_recovered:.2f} ({recovery_rate:.1f}%)"))
        
        # Group by category
        self.stdout.write("\n--- BREAKDOWN ---")
        categories = AuditLog.objects.values_list('diagnosed_category', flat=True).distinct()
        for cat in categories:
            if not cat: continue
            cat_logs = AuditLog.objects.filter(diagnosed_category=cat)
            cat_success = float(cat_logs.filter(outcome='success').aggregate(Sum('amount_recovered'))['amount_recovered__sum'] or 0.0)
            cat_total = float(sum(log.event.amount for log in cat_logs if log.event))
            cat_rate = (cat_success / cat_total * 100) if cat_total > 0 else 0.0
            self.stdout.write(f"{cat}: Rs {cat_success:.2f} recovered of Rs {cat_total:.2f} ({cat_rate:.1f}%)")
