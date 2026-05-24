from django.urls import path
from . import views

urlpatterns = [
    path('builder/', views.ai_builder, name='ai_builder'),
]
