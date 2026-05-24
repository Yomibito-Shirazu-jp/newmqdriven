from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Invoice, JournalEntry, PaymentRecipient
from masters.models import Customer

# 1. Invoice Views
@login_required
def invoice_list(request):
    invoices = Invoice.objects.all().order_by('-invoice_date', '-id')
    return render(request, "accounting/invoice_list.html", {"invoices": invoices})

@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    return render(request, "accounting/invoice_detail.html", {"invoice": invoice})

@login_required
def invoice_add(request):
    if request.method == "POST":
        invoice_code = request.POST.get("invoice_code")
        customer_id = request.POST.get("customer_id")
        invoice_date = request.POST.get("invoice_date")
        due_date = request.POST.get("due_date")
        subtotal_amount = request.POST.get("subtotal_amount") or 0
        tax_amount = request.POST.get("tax_amount") or 0
        total_amount = request.POST.get("total_amount") or 0
        status = request.POST.get("status") or "未請求"
        image_no = request.POST.get("image_no")
        vendor_name = request.POST.get("vendor_name")
        registration_number = request.POST.get("registration_number")
        
        customer = get_object_or_404(Customer, pk=customer_id)
        
        pk = request.POST.get("pk")
        if pk:
            invoice = get_object_or_404(Invoice, pk=pk)
            invoice.invoice_code = invoice_code
            invoice.customer = customer
            invoice.invoice_date = invoice_date
            invoice.due_date = due_date
            invoice.subtotal_amount = subtotal_amount
            invoice.tax_amount = tax_amount
            invoice.total_amount = total_amount
            invoice.status = status
            invoice.image_no = image_no
            invoice.vendor_name = vendor_name
            invoice.registration_number = registration_number
            invoice.save()
        else:
            Invoice.objects.create(
                invoice_code=invoice_code,
                customer=customer,
                invoice_date=invoice_date,
                due_date=due_date,
                subtotal_amount=subtotal_amount,
                tax_amount=tax_amount,
                total_amount=total_amount,
                status=status,
                image_no=image_no,
                vendor_name=vendor_name,
                registration_number=registration_number
            )
        return redirect("invoice_list")
        
    edit_id = request.GET.get("edit")
    edit_item = None
    if edit_id:
        edit_item = get_object_or_404(Invoice, pk=edit_id)
        
    customers = Customer.objects.all().order_by('customer_name')
    return render(request, "accounting/invoice_form.html", {
        "edit_item": edit_item,
        "customers": customers
    })

# 2. Journal Entry Views
@login_required
def journal_entry_list(request):
    entries = JournalEntry.objects.all().order_by('-entry_date', '-id')
    return render(request, "accounting/journal_entry_list.html", {"entries": entries})

@login_required
def journal_entry_detail(request, pk):
    entry = get_object_or_404(JournalEntry, pk=pk)
    return render(request, "accounting/journal_entry_detail.html", {"entry": entry})

@login_required
def journal_entry_add(request):
    if request.method == "POST":
        entry_number = request.POST.get("entry_number")
        entry_date = request.POST.get("entry_date")
        description = request.POST.get("description")
        status = request.POST.get("status") or "draft"
        total_debit = request.POST.get("total_debit") or 0
        total_credit = request.POST.get("total_credit") or 0
        
        pk = request.POST.get("pk")
        if pk:
            entry = get_object_or_404(JournalEntry, pk=pk)
            entry.entry_number = entry_number
            entry.entry_date = entry_date
            entry.description = description
            entry.status = status
            entry.total_debit = total_debit
            entry.total_credit = total_credit
            entry.save()
        else:
            JournalEntry.objects.create(
                entry_number=entry_number,
                entry_date=entry_date,
                description=description,
                status=status,
                total_debit=total_debit,
                total_credit=total_credit,
                created_by=request.user
            )
        return redirect("journal_entry_list")
        
    edit_id = request.GET.get("edit")
    edit_item = None
    if edit_id:
        edit_item = get_object_or_404(JournalEntry, pk=edit_id)
        
    return render(request, "accounting/journal_entry_form.html", {"edit_item": edit_item})

# 3. Payment Recipient Views
@login_required
def payment_recipient_list(request):
    recipients = PaymentRecipient.objects.all().order_by('name')
    return render(request, "accounting/payment_recipient_list.html", {"recipients": recipients})

@login_required
def payment_recipient_detail(request, pk):
    recipient = get_object_or_404(PaymentRecipient, pk=pk)
    return render(request, "accounting/payment_recipient_detail.html", {"recipient": recipient})

@login_required
def payment_recipient_add(request):
    if request.method == "POST":
        name = request.POST.get("name")
        bank_name = request.POST.get("bank_name")
        branch_name = request.POST.get("branch_name")
        account_type = request.POST.get("account_type")
        account_number = request.POST.get("account_number")
        account_holder = request.POST.get("account_holder")
        contact_person = request.POST.get("contact_person")
        phone = request.POST.get("phone")
        email = request.POST.get("email")
        
        pk = request.POST.get("pk")
        if pk:
            recipient = get_object_or_404(PaymentRecipient, pk=pk)
            recipient.name = name
            recipient.bank_name = bank_name
            recipient.branch_name = branch_name
            recipient.account_type = account_type
            recipient.account_number = account_number
            recipient.account_holder = account_holder
            recipient.contact_person = contact_person
            recipient.phone = phone
            recipient.email = email
            recipient.save()
        else:
            PaymentRecipient.objects.create(
                name=name,
                bank_name=bank_name,
                branch_name=branch_name,
                account_type=account_type,
                account_number=account_number,
                account_holder=account_holder,
                contact_person=contact_person,
                phone=phone,
                email=email
            )
        return redirect("payment_recipient_list")
        
    edit_id = request.GET.get("edit")
    edit_item = None
    if edit_id:
        edit_item = get_object_or_404(PaymentRecipient, pk=edit_id)
        
    return render(request, "accounting/payment_recipient_form.html", {"edit_item": edit_item})
