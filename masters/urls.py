from django.urls import path
from . import views

urlpatterns = [
    path("account-items/", views.account_item_list, name="account_item_list"),
    path("account-items/add/", views.account_item_add, name="account_item_add"),
    path("account-items/<int:pk>/", views.account_item_detail, name="account_item_detail"),
]
