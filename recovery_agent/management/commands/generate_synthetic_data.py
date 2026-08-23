import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from recovery_agent.models import FailedSubscriptionEvent, RecoveryCase

class Command(BaseCommand):
    help = 'Generates a synthetic batch of failed subscription events for testing'

    def handle(self, *args, **options):
        # Clear existing data
        FailedSubscriptionEvent.objects.all().delete()
        RecoveryCase.objects.all().delete()
        
        self.stdout.write("Cleared existing events and cases.")

        now = timezone.now()
        
        events = []
        
        # Scenario 1: Insufficient Funds (NACH Bounce) - typically HDFC or SBI
        for i in range(40):
            # Make half of them older than 3 days so they trigger past promises
            days_ago = random.randint(4, 7) if i < 20 else 0
            mins_ago = random.randint(10, 100)
            
            # Generate 3 events for the first 20 to simulate 2 previous retries
            num_events = 3 if i < 20 else 1
            for j in range(num_events):
                event_days_ago = days_ago + (num_events - 1 - j) * 2 # Space them out
                events.append(FailedSubscriptionEvent(
                    customer_id=f"cust_insf_{i}",
                    bank_name=f"BANK_INSF_{i}",
                    amount=random.choice([499.00, 999.00]),
                    decline_code="BAD_REQUEST_ERROR_ACCOUNT_INSUFFICIENT_BALANCE",
                    timestamp=now - timedelta(days=event_days_ago, minutes=mins_ago)
                ))

        # Scenario 2: Issuer Downtime (Clustered around a specific bank in a short time window)
        for i in range(20):
            events.append(FailedSubscriptionEvent(
                customer_id=f"cust_down_{i}",
                bank_name="AXIS", # Specifically clustered
                amount=random.choice([499.00, 1499.00]),
                decline_code="GATEWAY_ERROR_ISSUER_UNAVAILABLE",
                timestamp=now - timedelta(minutes=random.randint(1, 15))
            ))
            
        # Scenario 3: AFA Limit Breach (Amount > 15000 INR)
        for i in range(15):
            events.append(FailedSubscriptionEvent(
                customer_id=f"cust_afa_{i}",
                bank_name=random.choice(["HDFC", "SBI"]),
                amount=random.choice([16000.00, 25000.00]),
                decline_code="BAD_REQUEST_ERROR_PAYMENT_FAILED_DUE_TO_AFA_REQUIRED",
                timestamp=now - timedelta(minutes=random.randint(20, 200))
            ))
            
        # Scenario 4: Mandate Cancelled
        for i in range(5):
            events.append(FailedSubscriptionEvent(
                customer_id=f"cust_canc_{i}",
                bank_name="KOTAK",
                amount=499.00,
                decline_code="BAD_REQUEST_ERROR_MANDATE_REVOKED",
                timestamp=now - timedelta(minutes=random.randint(1, 300))
            ))
            
        FailedSubscriptionEvent.objects.bulk_create(events)
        
        # Checkout Abandonments
        from recovery_agent.models import CheckoutAbandonmentEvent
        import uuid
        CheckoutAbandonmentEvent.objects.all().delete()
        checkout_events = []
        
        # High value carts
        for i in range(10):
            checkout_events.append(CheckoutAbandonmentEvent(
                session_id=uuid.uuid4(),
                customer_id=f"cust_co_high_{i}",
                cart_amount=random.choice([6000.00, 10000.00]),
                product_ids=["prod_1", "prod_2"],
                last_activity_at=now - timedelta(minutes=random.randint(15, 60))
            ))
            
        # Distracted (normal value, one time)
        for i in range(20):
            checkout_events.append(CheckoutAbandonmentEvent(
                session_id=uuid.uuid4(),
                customer_id=None, # anonymous
                cart_amount=random.choice([1000.00, 2000.00]),
                product_ids=["prod_3"],
                last_activity_at=now - timedelta(minutes=random.randint(30, 120))
            ))
            
        # Serial abandoner
        for i in range(5):
            cust_id = f"cust_co_serial_{i}"
            for j in range(3):
                checkout_events.append(CheckoutAbandonmentEvent(
                    session_id=uuid.uuid4(),
                    customer_id=cust_id,
                    cart_amount=1500.00,
                    product_ids=["prod_4"],
                    last_activity_at=now - timedelta(days=2-j, minutes=30)
                ))
                
        CheckoutAbandonmentEvent.objects.bulk_create(checkout_events)
        
        # B2B Invoices
        from recovery_agent.models import Invoice
        Invoice.objects.all().delete()
        b2b_invoices = []
        
        # Severe delay (Over 60 days)
        for i in range(5):
            b2b_invoices.append(Invoice(
                business_id=f"business_severe_{i}",
                amount=random.choice([10000.00, 20000.00]),
                due_date=(now - timedelta(days=random.randint(65, 100))).date()
            ))
            
        # High value (Amount > 50000)
        for i in range(10):
            b2b_invoices.append(Invoice(
                business_id=f"business_high_{i}",
                amount=random.choice([60000.00, 120000.00]),
                due_date=(now - timedelta(days=random.randint(10, 40))).date()
            ))
            
        # Routine overdue
        for i in range(15):
            b2b_invoices.append(Invoice(
                business_id=f"business_routine_{i}",
                amount=random.choice([5000.00, 15000.00]),
                due_date=(now - timedelta(days=random.randint(5, 50))).date()
            ))
            
        Invoice.objects.bulk_create(b2b_invoices)
        
        self.stdout.write(self.style.SUCCESS(f"Successfully generated {len(events)} synthetic failed subscription events, {len(checkout_events)} checkout abandonments, and {len(b2b_invoices)} B2B invoices."))
