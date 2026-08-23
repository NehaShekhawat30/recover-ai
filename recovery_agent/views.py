from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Sum
from django.core.management import call_command
from django.views.decorators.csrf import csrf_exempt
from .models import FailedSubscriptionEvent, RecoveryCase, AuditLog, PromiseToPay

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

@csrf_exempt
def trigger_evaluate_promises(request):
    if request.method == "POST":
        try:
            call_command('evaluate_promises')
            return JsonResponse({"status": "success", "message": "Promise evaluation complete."})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)
    return JsonResponse({"error": "POST required"}, status=405)

def dashboard(request):
    from .models import CheckoutAbandonmentEvent, Invoice
    total_at_risk_sub = float(FailedSubscriptionEvent.objects.aggregate(Sum('amount'))['amount__sum'] or 0.0)
    total_at_risk_co = float(CheckoutAbandonmentEvent.objects.aggregate(Sum('cart_amount'))['cart_amount__sum'] or 0.0)
    total_at_risk_b2b = float(Invoice.objects.aggregate(Sum('amount'))['amount__sum'] or 0.0)
    total_at_risk = total_at_risk_sub + total_at_risk_co + total_at_risk_b2b
    
    # Compute total recovered from successful audit logs
    sub_recovered = float(AuditLog.objects.filter(pipeline_step='act', outcome='success').aggregate(Sum('amount_recovered'))['amount_recovered__sum'] or 0.0)
    co_recovered = float(AuditLog.objects.filter(pipeline_step='act_checkout', outcome='success').aggregate(Sum('amount_recovered'))['amount_recovered__sum'] or 0.0)
    b2b_recovered = float(AuditLog.objects.filter(pipeline_step='act_b2b', outcome='success').aggregate(Sum('amount_recovered'))['amount_recovered__sum'] or 0.0)
    total_recovered = sub_recovered + co_recovered + b2b_recovered
    
    if total_at_risk > 0:
        recovery_rate = (total_recovered / total_at_risk) * 100
    else:
        recovery_rate = 0.0

    cases = RecoveryCase.objects.all().order_by('-updated_at')[:10]
    audit_logs = AuditLog.objects.all().order_by('-timestamp')[:20]
    
    promises_pending = PromiseToPay.objects.filter(status='pending').count()
    promises_kept = PromiseToPay.objects.filter(status='kept').count()
    promises_broken = PromiseToPay.objects.filter(status='broken').count()

    context = {
        'total_at_risk': total_at_risk,
        'total_recovered': total_recovered,
        'sub_recovered': sub_recovered,
        'co_recovered': co_recovered,
        'b2b_recovered': b2b_recovered,
        'recovery_rate': recovery_rate,
        'recent_cases': cases,
        'recent_logs': audit_logs,
        'promises_pending': promises_pending,
        'promises_kept': promises_kept,
        'promises_broken': promises_broken,
    }
    return render(request, 'recovery_agent/dashboard.html', context)
