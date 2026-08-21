from rest_framework import serializers
from .models import FailedSubscriptionEvent, RecoveryCase, AuditLog

class FailedSubscriptionEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = FailedSubscriptionEvent
        fields = ['event_id', 'customer_id', 'bank_name', 'amount', 'decline_code', 'timestamp', 'status', 'created_at']
        read_only_fields = ['event_id', 'status', 'created_at']

class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = ['id', 'pipeline_step', 'diagnosed_category', 'action_taken', 'reasoning', 'outcome', 'amount_recovered', 'timestamp']

class RecoveryCaseSerializer(serializers.ModelSerializer):
    audit_trail = AuditLogSerializer(source='auditlog_set', many=True, read_only=True)
    
    class Meta:
        model = RecoveryCase
        fields = ['id', 'customer_id', 'status', 'total_amount_recovered', 'retry_count', 'contact_count', 'created_at', 'updated_at', 'audit_trail']
