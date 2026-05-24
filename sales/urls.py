from django.urls import path
from . import views

urlpatterns = [
    path("analysis/", views.mq_analysis, name="mq_analysis"),
    path("customers/", views.customer_list, name="customer_list"),
    path("customers/add/", views.customer_add, name="customer_add"),
    path("customers/<int:pk>/", views.customer_detail, name="customer_detail"),
    
    path("leads/", views.lead_list, name="lead_list"),
    path("leads/add/", views.lead_add, name="lead_add"),
    path("leads/<int:pk>/", views.lead_detail, name="lead_detail"),
    
    path("projects/", views.project_list, name="project_list"),
    path("projects/add/", views.project_add, name="project_add"),
    path("projects/<int:pk>/", views.project_detail, name="project_detail"),
    
    path("estimates/", views.estimate_list, name="estimate_list"),
    path("estimates/add/", views.estimate_add, name="estimate_add"),
    path("estimates/<int:pk>/", views.estimate_detail, name="estimate_detail"),
]
