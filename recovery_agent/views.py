from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Sum
from django.core.management import call_command
from django.views.decorators.csrf import csrf_exempt
from .models import FailedSubscriptionEvent, RecoveryCase, AuditLog

@csrf_exempt
def trigger_generate_data(request):
    if request.method == "POST":
        try:
            call_command('generate_synthetic_data')
            return JsonResponse({"status": "success", "message": "Successfully generated synthetic events."})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)
    return JsonResponse({"error": "POST required"}, status=405)

@csrf_exempt
def trigger_run_batch(request):
    if request.method == "POST":
        try:
            call_command('run_batch_recovery')
            return JsonResponse({"status": "success", "message": "Pipeline execution complete."})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)
    return JsonResponse({"error": "POST required"}, status=405)

def dashboard(request):
    total_at_risk = float(FailedSubscriptionEvent.objects.aggregate(Sum('amount'))['amount__sum'] or 0.0)
    
    # Compute total recovered from successful audit logs
    total_recovered = float(AuditLog.objects.filter(outcome='success').aggregate(Sum('amount_recovered'))['amount_recovered__sum'] or 0.0)
    
    if total_at_risk > 0:
        recovery_rate = (total_recovered / total_at_risk) * 100
    else:
        recovery_rate = 0.0

    cases = RecoveryCase.objects.all().order_by('-created_at')[:10]
    audit_logs = AuditLog.objects.all().order_by('-timestamp')[:20]

    context = {
        'total_at_risk': total_at_risk,
        'total_recovered': total_recovered,
        'recovery_rate': recovery_rate,
        'recent_cases': cases,
        'recent_logs': audit_logs,
    }
    return render(request, 'recovery_agent/dashboard.html', context)
