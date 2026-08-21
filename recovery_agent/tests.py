import datetime
from django.test import TestCase
from django.utils import timezone
from .models import FailedSubscriptionEvent, RecoveryCase
from .compliance import ComplianceEngine
from .rules import RulesEngine
from .services import RecoveryPipeline

class ComplianceEngineTests(TestCase):
    def setUp(self):
        self.now = timezone.now()
        self.event = FailedSubscriptionEvent.objects.create(
            customer_id="cust_test_1",
            amount=500.00,
            decline_code="BAD_REQUEST_ERROR_ACCOUNT_INSUFFICIENT_BALANCE",
            timestamp=self.now
        )
        self.case = RecoveryCase.objects.create(customer_id="cust_test_1")

    def test_rbi_limit_blocks_automated_retry(self):
        self.event.amount = 16000.00
        self.event.save()
        
        final_action, reason = ComplianceEngine.evaluate("schedule_nach_retry", self.event, self.case)
        self.assertEqual(final_action, "request_customer_afa_approval")
        self.assertIn(">15k", reason)
        
    def test_contact_fatigue_blocks_spam(self):
        self.case.contact_count = 2
        self.case.save()
        
        final_action, reason = ComplianceEngine.evaluate("request_customer_afa_approval", self.event, self.case)
        self.assertEqual(final_action, "stop_pursuing")
        self.assertIn("frequency limit", reason)
        
    def test_nach_timing_blocks_weekend(self):
        # Saturday is 5 in weekday()
        saturday = datetime.date(2026, 8, 22) # Just need any Saturday
        
        final_action, reason = ComplianceEngine.evaluate("schedule_nach_retry", self.event, self.case, simulated_date=saturday)
        self.assertEqual(final_action, "delay_nach_presentation")
        self.assertIn("non-working days", reason)


class PipelineIdempotencyTests(TestCase):
    def setUp(self):
        self.now = timezone.now()
        self.event = FailedSubscriptionEvent.objects.create(
            customer_id="cust_test_idem",
            amount=500.00,
            decline_code="BAD_REQUEST_ERROR_MANDATE_REVOKED",
            timestamp=self.now
        )
        
    def test_pipeline_is_idempotent(self):
        # Process first time
        case1 = RecoveryPipeline.process_event(self.event)
        self.assertIsNotNone(case1)
        self.assertEqual(self.event.status, 'processed')
        
        # Process second time
        case2 = RecoveryPipeline.process_event(self.event)
        self.assertIsNone(case2)
        
        # Ensure only one audit log was created for this event
        logs = case1.auditlog_set.all()
        self.assertEqual(logs.count(), 1)
