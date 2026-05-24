from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib.auth import get_user_model
from django.contrib import messages
from .models import Lead, Project, Estimate, Customer
from decimal import Decimal

User = get_user_model()

# ==========================================
# CUSTOMERS
# ==========================================
@login_required
def customer_list(request):
    customers_list = Customer.objects.all().order_by('-id')
    paginator = Paginator(customers_list, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, "sales/customer_list.html", {"page_obj": page_obj})

@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    projects = Project.objects.filter(customer=customer).order_by('-created_at')[:10]
    return render(request, "sales/customer_detail.html", {"customer": customer, "projects": projects})

@login_required
def customer_add(request):
    edit_item = None
    edit_pk = request.GET.get('edit') or request.POST.get('pk')
    if edit_pk:
        edit_item = get_object_or_404(Customer, pk=edit_pk)
    
    if request.method == "POST":
        customer_name = request.POST.get('customer_name')
        industry = request.POST.get('industry')
        contact_email = request.POST.get('contact_email')
        contact_phone = request.POST.get('contact_phone')
        address = request.POST.get('address')
        
        if customer_name:
            if edit_item:
                edit_item.customer_name = customer_name
                edit_item.industry = industry
                edit_item.contact_email = contact_email
                edit_item.contact_phone = contact_phone
                edit_item.address = address
                edit_item.save()
                messages.success(request, f"顧客 '{customer_name}' を更新しました。")
            else:
                new_cust = Customer.objects.create(
                    customer_name=customer_name,
                    industry=industry,
                    contact_email=contact_email,
                    contact_phone=contact_phone,
                    address=address
                )
                messages.success(request, f"顧客 '{customer_name}' を登録しました。")
            return redirect('customer_list')
            
    return render(request, "sales/customer_form.html", {
        "edit_item": edit_item
    })

# ==========================================
# LEADS
# ==========================================
@login_required
def lead_list(request):
    leads_list = Lead.objects.all().order_by('-created_at')
    paginator = Paginator(leads_list, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, "sales/lead_list.html", {"page_obj": page_obj})

@login_required
def lead_detail(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    return render(request, "sales/lead_detail.html", {"lead": lead})

@login_required
def lead_add(request):
    edit_item = None
    edit_pk = request.GET.get('edit') or request.POST.get('pk')
    if edit_pk:
        edit_item = get_object_or_404(Lead, pk=edit_pk)
        
    users = User.objects.all()
    
    if request.method == "POST":
        name = request.POST.get('name')
        company = request.POST.get('company')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        status = request.POST.get('status')
        source = request.POST.get('source')
        notes = request.POST.get('notes')
        assigned_to_id = request.POST.get('assigned_to_id')
        
        assigned_to = None
        if assigned_to_id:
            assigned_to = get_object_or_404(User, pk=assigned_to_id)
            
        if name:
            if edit_item:
                edit_item.name = name
                edit_item.company = company
                edit_item.email = email
                edit_item.phone = phone
                edit_item.status = status
                edit_item.source = source
                edit_item.notes = notes
                edit_item.assigned_to = assigned_to
                edit_item.save()
                messages.success(request, f"リード '{name}' を更新しました。")
            else:
                Lead.objects.create(
                    name=name,
                    company=company,
                    email=email,
                    phone=phone,
                    status=status,
                    source=source,
                    notes=notes,
                    assigned_to=assigned_to
                )
                messages.success(request, f"リード '{name}' を登録しました。")
            return redirect('lead_list')
            
    return render(request, "sales/lead_form.html", {
        "edit_item": edit_item,
        "users": users
    })

# ==========================================
# PROJECTS
# ==========================================
@login_required
def project_list(request):
    projects_list = Project.objects.all().select_related('customer', 'sales_user').order_by('-created_at')
    paginator = Paginator(projects_list, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, "sales/project_list.html", {"page_obj": page_obj})

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    estimates = Estimate.objects.filter(project=project).order_by('-created_at')
    return render(request, "sales/project_detail.html", {"project": project, "estimates": estimates})

@login_required
def project_add(request):
    edit_item = None
    edit_pk = request.GET.get('edit') or request.POST.get('pk')
    if edit_pk:
        edit_item = get_object_or_404(Project, pk=edit_pk)
        
    customers = Customer.objects.all().order_by('customer_name')
    users = User.objects.all()
    
    if request.method == "POST":
        project_code = request.POST.get('project_code')
        project_name = request.POST.get('project_name')
        customer_id = request.POST.get('customer_id')
        sales_user_id = request.POST.get('sales_user_id')
        status = request.POST.get('status')
        delivery_date = request.POST.get('delivery_date') or None
        amount = Decimal(request.POST.get('amount') or 0)
        total_cost = Decimal(request.POST.get('total_cost') or 0)
        
        customer = get_object_or_404(Customer, pk=customer_id)
        sales_user = None
        if sales_user_id:
            sales_user = get_object_or_404(User, pk=sales_user_id)
            
        if project_name and customer:
            if edit_item:
                edit_item.project_code = project_code
                edit_item.project_name = project_name
                edit_item.customer = customer
                edit_item.sales_user = sales_user
                edit_item.status = status
                edit_item.delivery_date = delivery_date
                edit_item.amount = amount
                edit_item.total_cost = total_cost
                edit_item.save()
                messages.success(request, f"プロジェクト '{project_name}' を更新しました。")
            else:
                Project.objects.create(
                    project_code=project_code,
                    project_name=project_name,
                    customer=customer,
                    sales_user=sales_user,
                    status=status,
                    delivery_date=delivery_date,
                    amount=amount,
                    total_cost=total_cost
                )
                messages.success(request, f"プロジェクト '{project_name}' を登録しました。")
            return redirect('project_list')
            
    return render(request, "sales/project_form.html", {
        "edit_item": edit_item,
        "customers": customers,
        "users": users
    })

# ==========================================
# ESTIMATES
# ==========================================
@login_required
def estimate_list(request):
    estimates_list = Estimate.objects.all().select_related('project__customer').order_by('-created_at')
    paginator = Paginator(estimates_list, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, "sales/estimate_list.html", {"page_obj": page_obj})

@login_required
def estimate_detail(request, pk):
    estimate = get_object_or_404(Estimate, pk=pk)
    return render(request, "sales/estimate_detail.html", {"estimate": estimate})

@login_required
def estimate_add(request):
    edit_item = None
    edit_pk = request.GET.get('edit') or request.POST.get('pk')
    if edit_pk:
        edit_item = get_object_or_404(Estimate, pk=edit_pk)
        
    projects = Project.objects.all().order_by('-created_at')[:100]
    
    if request.method == "POST":
        project_id = request.POST.get('project_id')
        estimate_number = request.POST.get('estimate_number')
        pattern_name = request.POST.get('pattern_name')
        title = request.POST.get('title')
        status = request.POST.get('status')
        subtotal = Decimal(request.POST.get('subtotal') or 0)
        consumption_tax = Decimal(request.POST.get('consumption_tax') or 0)
        total = Decimal(request.POST.get('total') or 0)
        variable_cost = Decimal(request.POST.get('variable_cost') or 0)
        
        project = get_object_or_404(Project, pk=project_id)
        
        if title and project:
            mq_amount = subtotal - variable_cost
            mq_rate = (mq_amount / subtotal * 100) if subtotal > 0 else 0
            
            if edit_item:
                edit_item.project = project
                edit_item.estimate_number = estimate_number
                edit_item.pattern_name = pattern_name
                edit_item.title = title
                edit_item.status = status
                edit_item.subtotal = subtotal
                edit_item.consumption_tax = consumption_tax
                edit_item.total = total
                edit_item.variable_cost = variable_cost
                edit_item.mq_amount = mq_amount
                edit_item.mq_rate = mq_rate
                edit_item.save()
                messages.success(request, f"見積 '{title}' を更新しました。")
            else:
                Estimate.objects.create(
                    project=project,
                    estimate_number=estimate_number,
                    pattern_name=pattern_name,
                    title=title,
                    status=status,
                    subtotal=subtotal,
                    consumption_tax=consumption_tax,
                    total=total,
                    variable_cost=variable_cost,
                    mq_amount=mq_amount,
                    mq_rate=mq_rate
                )
                messages.success(request, f"見積 '{title}' を登録しました。")
            return redirect('estimate_list')
            
    return render(request, "sales/estimate_form.html", {
        "edit_item": edit_item,
        "projects": projects
    })

from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth

@login_required
def mq_analysis(request):
    # Fetch filter options
    industries = Customer.objects.values_list('customer_division', flat=True).distinct()
    industries = [i for i in industries if i] # Filter out None or empty values
    users = User.objects.all().order_by('username')
    
    # Get request params
    group_by = request.GET.get('group_by', 'customer')
    selected_industry = request.GET.get('industry', '')
    selected_user_id = request.GET.get('sales_user_id', '')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    
    # Filter projects
    projects = Project.objects.all()
    if selected_industry:
        projects = projects.filter(customer__customer_division=selected_industry)
    if selected_user_id:
        projects = projects.filter(sales_user_id=selected_user_id)
    if start_date:
        projects = projects.filter(created_at__gte=start_date)
    if end_date:
        projects = projects.filter(created_at__lte=end_date)
        
    # Aggregate and group
    aggregated_data = []
    
    if group_by == 'sales_user':
        qs = projects.values('sales_user__id', 'sales_user__username')\
                     .annotate(
                         count=Count('id'),
                         total_pq=Sum('amount'),
                         total_vq=Sum('total_cost')
                     ).order_by('-total_pq')
        for item in qs:
            aggregated_data.append({
                "group_name": item.get('sales_user__username') or "担当者未設定",
                "count": item['count'],
                "total_pq": item['total_pq'] or 0,
                "total_vq": item['total_vq'] or 0,
            })
            
    elif group_by == 'industry':
        qs = projects.values('customer__customer_division')\
                     .annotate(
                         count=Count('id'),
                         total_pq=Sum('amount'),
                         total_vq=Sum('total_cost')
                     ).order_by('-total_pq')
        for item in qs:
            aggregated_data.append({
                "group_name": item.get('customer__customer_division') or "業種未設定",
                "count": item['count'],
                "total_pq": item['total_pq'] or 0,
                "total_vq": item['total_vq'] or 0,
            })
            
    elif group_by == 'status':
        qs = projects.values('status')\
                     .annotate(
                         count=Count('id'),
                         total_pq=Sum('amount'),
                         total_vq=Sum('total_cost')
                     ).order_by('-total_pq')
        for item in qs:
            aggregated_data.append({
                "group_name": item.get('status') or "ステータス未設定",
                "count": item['count'],
                "total_pq": item['total_pq'] or 0,
                "total_vq": item['total_vq'] or 0,
            })
            
    elif group_by == 'month':
        qs = projects.annotate(month=TruncMonth('created_at'))\
                     .values('month')\
                     .annotate(
                         count=Count('id'),
                         total_pq=Sum('amount'),
                         total_vq=Sum('total_cost')
                     ).order_by('-month')
        for item in qs:
            aggregated_data.append({
                "group_name": item['month'].strftime('%Y-%m') if item.get('month') else "月未設定",
                "count": item['count'],
                "total_pq": item['total_pq'] or 0,
                "total_vq": item['total_vq'] or 0,
            })
            
    else: # Default: customer
        qs = projects.values('customer__id', 'customer__customer_name')\
                     .annotate(
                         count=Count('id'),
                         total_pq=Sum('amount'),
                         total_vq=Sum('total_cost')
                     ).order_by('-total_pq')
        for item in qs:
            aggregated_data.append({
                "group_name": item.get('customer__customer_name') or "顧客名未設定",
                "count": item['count'],
                "total_pq": item['total_pq'] or 0,
                "total_vq": item['total_vq'] or 0,
            })
            
    # Calculate MQ and rate for each item
    for item in aggregated_data:
        pq = item['total_pq']
        vq = item['total_vq']
        mq = pq - vq
        rate = round((mq / pq * 100), 2) if pq > 0 else 0
        item['total_mq'] = mq
        item['mq_rate'] = rate
        
    # Calculate grand totals
    grand_count = sum(x['count'] for x in aggregated_data)
    grand_pq = sum(x['total_pq'] for x in aggregated_data)
    grand_vq = sum(x['total_vq'] for x in aggregated_data)
    grand_mq = grand_pq - grand_vq
    grand_rate = round((grand_mq / grand_pq * 100), 2) if grand_pq > 0 else 0
    
    context = {
        "industries": industries,
        "users": users,
        "group_by": group_by,
        "selected_industry": selected_industry,
        "selected_user_id": selected_user_id,
        "start_date": start_date,
        "end_date": end_date,
        "aggregated_data": aggregated_data,
        "grand_count": grand_count,
        "grand_pq": grand_pq,
        "grand_vq": grand_vq,
        "grand_mq": grand_mq,
        "grand_rate": grand_rate,
    }
    return render(request, "sales/mq_analysis.html", context)

