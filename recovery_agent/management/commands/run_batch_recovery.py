from django.core.management.base import BaseCommand
from django.db.models import Sum
from recovery_agent.models import FailedSubscriptionEvent, RecoveryCase, AuditLog
from recovery_agent.services import RecoveryPipeline

class Command(BaseCommand):
    help = 'Runs the recovery pipeline across all pending failed subscription events'

    def handle(self, *args, **options):
        from recovery_agent.models import CheckoutAbandonmentEvent, Invoice
        
        pending_events = FailedSubscriptionEvent.objects.filter(status='pending').order_by('timestamp')
        pending_checkouts = CheckoutAbandonmentEvent.objects.filter(status='pending').order_by('last_activity_at')
        pending_b2b = Invoice.objects.filter(status='pending').order_by('due_date')
        
        if not pending_events.exists() and not pending_checkouts.exists() and not pending_b2b.exists():
            self.stdout.write(self.style.WARNING("No pending events, checkouts, or B2B invoices to process."))
            return

        self.stdout.write(f"Processing {pending_events.count()} pending subscription events...")
        processed_subs = 0
        for event in pending_events:
            RecoveryPipeline.process_event(event)
            processed_subs += 1
            
        self.stdout.write(f"Processing {pending_checkouts.count()} pending checkout events...")
        processed_checkouts = 0
        for event in pending_checkouts:
            RecoveryPipeline.process_checkout_event(event)
            processed_checkouts += 1
            
        self.stdout.write(f"Processing {pending_b2b.count()} pending B2B invoices...")
        processed_b2b = 0
        for invoice in pending_b2b:
            RecoveryPipeline.process_b2b_invoice(invoice)
            processed_b2b += 1

        self.stdout.write(self.style.SUCCESS(f"Successfully processed {processed_subs} subscriptions, {processed_checkouts} checkouts, and {processed_b2b} B2B invoices."))
        
        # Output summary metrics for the console
        total_sub_risk = FailedSubscriptionEvent.objects.aggregate(Sum('amount'))['amount__sum'] or 0.0
        total_co_risk = CheckoutAbandonmentEvent.objects.aggregate(Sum('cart_amount'))['cart_amount__sum'] or 0.0
        total_b2b_risk = Invoice.objects.aggregate(Sum('amount'))['amount__sum'] or 0.0
        
        sub_recovered = AuditLog.objects.filter(pipeline_step='act', outcome='success').aggregate(Sum('amount_recovered'))['amount_recovered__sum'] or 0.0
        co_recovered = AuditLog.objects.filter(pipeline_step='act_checkout', outcome='success').aggregate(Sum('amount_recovered'))['amount_recovered__sum'] or 0.0
        b2b_recovered = AuditLog.objects.filter(pipeline_step='act_b2b', outcome='success').aggregate(Sum('amount_recovered'))['amount_recovered__sum'] or 0.0
        
        self.stdout.write("\n--- RECOVERY METRICS ---")
        self.stdout.write(f"Subscription Risk: Rs {total_sub_risk:.2f} | Recovered: Rs {sub_recovered:.2f}")
        self.stdout.write(f"Checkout Risk:     Rs {total_co_risk:.2f} | Recovered: Rs {co_recovered:.2f}")
        self.stdout.write(f"B2B Risk:          Rs {total_b2b_risk:.2f} | Recovered: Rs {b2b_recovered:.2f}")
        self.stdout.write(self.style.SUCCESS(f"Total Recovered:   Rs {sub_recovered + co_recovered + b2b_recovered:.2f}"))
