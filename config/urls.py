from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("app/dashboard/", include("dashboard.urls")),
    path("app/sales/", include("sales.urls")),
    path("app/masters/", include("masters.urls")),
    path("app/accounting/", include("accounting.urls")),
    path("app/approvals/", include("approvals.urls")),
    path("app/ai/", include("ai.urls")),
    path("", lambda request: redirect("app/dashboard/", permanent=False)),
]
