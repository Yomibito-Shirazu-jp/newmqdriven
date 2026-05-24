from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from sales.models import Lead, Project, Estimate
from accounting.models import Invoice

@login_required
def index(request):
    total_leads = Lead.objects.count()
    total_projects = Project.objects.count()
    total_invoices = Invoice.objects.count()
    
    # Calculate MQ aggregations
    metrics = Project.objects.aggregate(
        total_pq=Sum('amount'),
        total_vq=Sum('total_cost')
    )
    
    total_pq = metrics.get('total_pq') or 0
    total_vq = metrics.get('total_vq') or 0
    total_mq = total_pq - total_vq
    mq_rate = round((total_mq / total_pq * 100), 2) if total_pq > 0 else 0
    vq_rate = round(100 - mq_rate, 2)
    
    context = {
        "total_leads": total_leads,
        "total_projects": total_projects,
        "total_invoices": total_invoices,
        "total_pq": total_pq,
        "total_vq": total_vq,
        "total_mq": total_mq,
        "mq_rate": mq_rate,
        "vq_rate": vq_rate,
    }
    return render(request, "dashboard/index.html", context)
