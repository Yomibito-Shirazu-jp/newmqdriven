from django.urls import path
from . import views

urlpatterns = [
    path("invoices/", views.invoice_list, name="invoice_list"),
    path("invoices/add/", views.invoice_add, name="invoice_add"),
    path("invoices/<int:pk>/", views.invoice_detail, name="invoice_detail"),
    
    path("journal-entries/", views.journal_entry_list, name="journal_entry_list"),
    path("journal-entries/add/", views.journal_entry_add, name="journal_entry_add"),
    path("journal-entries/<int:pk>/", views.journal_entry_detail, name="journal_entry_detail"),
    
    path("payment-recipients/", views.payment_recipient_list, name="payment_recipient_list"),
    path("payment-recipients/add/", views.payment_recipient_add, name="payment_recipient_add"),
    path("payment-recipients/<int:pk>/", views.payment_recipient_detail, name="payment_recipient_detail"),
]
