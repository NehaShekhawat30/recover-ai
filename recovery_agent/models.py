from django.db import models
import uuid

class FailedSubscriptionEvent(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processed', 'Processed'),
        ('ignored', 'Ignored'),
    ]

    event_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer_id = models.CharField(max_length=100)
    bank_name = models.CharField(max_length=100, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    decline_code = models.CharField(max_length=100)
    timestamp = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer_id} - {self.decline_code} - {self.status}"

class RecoveryCase(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('recovered', 'Recovered'),
        ('closed_unrecovered', 'Closed (Unrecovered)'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='open')
    retry_count = models.IntegerField(default=0)
    contact_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def total_amount_recovered(self):
        # Dynamically computed from successful AuditLog entries
        success_logs = self.auditlog_set.filter(outcome='success')
        return sum(log.amount_recovered for log in success_logs if log.amount_recovered) or 0.0

    @property
    def has_broken_promise(self):
        return self.promisetopay_set.filter(status='broken').exists()

    def __str__(self):
        return f"Case {self.id} for {self.customer_id} - {self.status}"

class AuditLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case = models.ForeignKey(RecoveryCase, on_delete=models.CASCADE)
    event = models.ForeignKey(FailedSubscriptionEvent, on_delete=models.SET_NULL, null=True, blank=True)
    checkout_event = models.ForeignKey('CheckoutAbandonmentEvent', on_delete=models.SET_NULL, null=True, blank=True)
    b2b_invoice = models.ForeignKey('Invoice', on_delete=models.SET_NULL, null=True, blank=True)
    
    pipeline_step = models.CharField(max_length=50) # 'diagnose', 'decide', 'compliance_check', 'act'
    diagnosed_category = models.CharField(max_length=100, blank=True, null=True)
    action_taken = models.CharField(max_length=100, blank=True, null=True)
    
    reasoning = models.JSONField(default=dict)
    outcome = models.CharField(max_length=50, blank=True, null=True)
    amount_recovered = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Log {self.pipeline_step} for Case {self.case.id}"

class PromiseToPay(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('kept', 'Kept'),
        ('broken', 'Broken'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case = models.ForeignKey(RecoveryCase, on_delete=models.CASCADE)
    promised_date = models.DateField()
    promised_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['case'],
                condition=models.Q(status='pending'),
                name='unique_pending_promise_per_case'
            )
        ]

    def __str__(self):
        return f"Promise {self.id} for Case {self.case.id} - {self.status}"

class CheckoutAbandonmentEvent(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processed', 'Processed'),
        ('ignored', 'Ignored'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.UUIDField()
    customer_id = models.CharField(max_length=100, blank=True, null=True)
    cart_amount = models.DecimalField(max_digits=10, decimal_places=2)
    product_ids = models.JSONField(default=list)
    last_activity_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Checkout {self.session_id} - {self.status}"

class Invoice(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processed', 'Processed'),
        ('ignored', 'Ignored'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business_id = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Invoice {self.id} for {self.business_id} - {self.status}"
