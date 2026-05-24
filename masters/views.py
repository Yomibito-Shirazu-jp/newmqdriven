from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import AccountItem

@login_required
def account_item_list(request):
    items = AccountItem.objects.all().order_by('code')
    return render(request, "masters/account_item_list.html", {"items": items})

@login_required
def account_item_detail(request, pk):
    item = get_object_or_404(AccountItem, pk=pk)
    return render(request, "masters/account_item_detail.html", {"item": item})

@login_required
def account_item_add(request):
    if request.method == "POST":
        code = request.POST.get("code")
        name = request.POST.get("name")
        account_type = request.POST.get("account_type")
        is_active = request.POST.get("is_active") == "on"
        
        # Simple create or edit
        pk = request.POST.get("pk")
        if pk:
            item = get_object_or_404(AccountItem, pk=pk)
            item.code = code
            item.name = name
            item.account_type = account_type
            item.is_active = is_active
            item.save()
        else:
            AccountItem.objects.create(
                code=code,
                name=name,
                account_type=account_type,
                is_active=is_active
            )
        return redirect("account_item_list")
        
    # Edit form check
    edit_id = request.GET.get("edit")
    edit_item = None
    if edit_id:
        edit_item = get_object_or_404(AccountItem, pk=edit_id)
        
    return render(request, "masters/account_item_form.html", {"edit_item": edit_item})
