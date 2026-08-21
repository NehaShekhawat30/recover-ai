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
            events.append(FailedSubscriptionEvent(
                customer_id=f"cust_insf_{i}",
                bank_name=random.choice(["HDFC", "SBI", "ICICI"]),
                amount=random.choice([499.00, 999.00]),
                decline_code="BAD_REQUEST_ERROR_ACCOUNT_INSUFFICIENT_BALANCE",
                timestamp=now - timedelta(minutes=random.randint(10, 100))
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
        
        self.stdout.write(self.style.SUCCESS(f"Successfully generated {len(events)} synthetic failed subscription events."))
