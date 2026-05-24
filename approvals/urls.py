from django.urls import path
from . import views

urlpatterns = [
    path("applications/", views.application_list, name="application_list"),
    path("applications/add/", views.application_add, name="application_add"),
    path("applications/<int:pk>/", views.application_detail, name="application_detail"),
    
    path("routes/", views.approval_route_list, name="approval_route_list"),
    path("routes/add/", views.approval_route_add, name="approval_route_add"),
    path("routes/<int:pk>/", views.approval_route_detail, name="approval_route_detail"),
]
