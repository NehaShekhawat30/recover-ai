from rest_framework import viewsets, mixins
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import RecoveryCase, FailedSubscriptionEvent
from .serializers import RecoveryCaseSerializer, FailedSubscriptionEventSerializer

class FailedSubscriptionEventViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    """
    API endpoint that allows external systems (or judges) to ingest their own failed subscription events.
    Send a POST request with: { "customer_id": "...", "bank_name": "...", "amount": "...", "decline_code": "...", "timestamp": "YYYY-MM-DDTHH:MM:SSZ" }
    """
    queryset = FailedSubscriptionEvent.objects.all()
    serializer_class = FailedSubscriptionEventSerializer


class RecoveryCaseViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows recovery cases and their full audit trail to be viewed.
    We expose ReadOnly to ensure the audit log remains immutable from the outside.
    """
    queryset = RecoveryCase.objects.all().order_by('-created_at')
    serializer_class = RecoveryCaseSerializer
    lookup_field = 'customer_id'

    @action(detail=True, methods=['get'])
    def audit_trail(self, request, customer_id=None):
        """
        Returns just the detailed audit trail for a specific customer's recovery case.
        """
        case = self.get_object()
        serializer = self.get_serializer(case)
        return Response(serializer.data.get('audit_trail', []))
