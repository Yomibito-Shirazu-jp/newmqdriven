from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Application, ApprovalRoute, ApplicationCode
from django.contrib.auth import get_user_model
import json

User = get_user_model()

# 1. Application Views
@login_required
def application_list(request):
    applications = Application.objects.all().order_by('-created_at')
    return render(request, "approvals/application_list.html", {"applications": applications})

@login_required
def application_detail(request, pk):
    application = get_object_or_404(Application, pk=pk)
    # Parse form data JSON if needed
    form_data = {}
    if application.form_data:
        if isinstance(application.form_data, str):
            try:
                form_data = json.loads(application.form_data)
            except:
                form_data = {}
        else:
            form_data = application.form_data
            
    return render(request, "approvals/application_detail.html", {
        "application": application,
        "form_data": form_data
    })

@login_required
def application_add(request):
    if request.method == "POST":
        application_code_id = request.POST.get("application_code_id")
        status = request.POST.get("status") or "draft"
        accounting_status = request.POST.get("accounting_status") or "none"
        handling_status = request.POST.get("handling_status")
        document_url = request.POST.get("document_url")
        route_id = request.POST.get("approval_route_id")
        approver_id = request.POST.get("approver_id")
        
        # Simple JSON data
        form_data_raw = request.POST.get("form_data_raw") or "{}"
        try:
            form_data = json.loads(form_data_raw)
        except:
            form_data = {}
            
        app_code = get_object_or_404(ApplicationCode, pk=application_code_id)
        route = get_object_or_404(ApprovalRoute, pk=route_id)
        approver = get_object_or_404(User, pk=approver_id) if approver_id else None
        
        pk = request.POST.get("pk")
        if pk:
            app = get_object_or_404(Application, pk=pk)
            app.application_code = app_code
            app.status = status
            app.accounting_status = accounting_status
            app.handling_status = handling_status
            app.document_url = document_url
            app.approval_route = route
            app.approver = approver
            app.form_data = form_data
            app.save()
        else:
            Application.objects.create(
                applicant=request.user,
                application_code=app_code,
                status=status,
                accounting_status=accounting_status,
                handling_status=handling_status,
                document_url=document_url,
                approval_route=route,
                approver=approver,
                form_data=form_data
            )
        return redirect("application_list")
        
    edit_id = request.GET.get("edit")
    edit_item = None
    edit_form_data_str = "{}"
    if edit_id:
        edit_item = get_object_or_404(Application, pk=edit_id)
        if edit_item.form_data:
            if isinstance(edit_item.form_data, str):
                edit_form_data_str = edit_item.form_data
            else:
                edit_form_data_str = json.dumps(edit_item.form_data, ensure_ascii=False)
                
    app_codes = ApplicationCode.objects.all().order_by('name')
    routes = ApprovalRoute.objects.all().order_by('name')
    users = User.objects.all().order_by('username')
    
    return render(request, "approvals/application_form.html", {
        "edit_item": edit_item,
        "edit_form_data_str": edit_form_data_str,
        "app_codes": app_codes,
        "routes": routes,
        "users": users
    })

# 2. Approval Route Views
@login_required
def approval_route_list(request):
    routes = ApprovalRoute.objects.all().order_by('-created_at')
    return render(request, "approvals/approval_route_list.html", {"routes": routes})

@login_required
def approval_route_detail(request, pk):
    route = get_object_or_404(ApprovalRoute, pk=pk)
    
    route_steps = []
    if route.route_data:
        if isinstance(route.route_data, str):
            try:
                route_steps = json.loads(route.route_data)
            except:
                route_steps = []
        else:
            route_steps = route.route_data
            
    return render(request, "approvals/approval_route_detail.html", {
        "route": route,
        "route_steps": route_steps
    })

@login_required
def approval_route_add(request):
    if request.method == "POST":
        name = request.POST.get("name")
        route_data_raw = request.POST.get("route_data_raw") or "[]"
        try:
            route_data = json.loads(route_data_raw)
        except:
            route_data = []
            
        pk = request.POST.get("pk")
        if pk:
            route = get_object_or_404(ApprovalRoute, pk=pk)
            route.name = name
            route.route_data = route_data
            route.save()
        else:
            ApprovalRoute.objects.create(
                name=name,
                route_data=route_data
            )
        return redirect("approval_route_list")
        
    edit_id = request.GET.get("edit")
    edit_item = None
    edit_route_data_str = "[]"
    if edit_id:
        edit_item = get_object_or_404(ApprovalRoute, pk=edit_id)
        if edit_item.route_data:
            if isinstance(edit_item.route_data, str):
                edit_route_data_str = edit_item.route_data
            else:
                edit_route_data_str = json.dumps(edit_item.route_data, ensure_ascii=False)
                
    return render(request, "approvals/approval_route_form.html", {
        "edit_item": edit_item,
        "edit_route_data_str": edit_route_data_str
    })
