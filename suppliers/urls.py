from django.urls import path
from . import views

app_name = 'suppliers'

urlpatterns = [
    path('', views.supplier_list, name='list'),
    path('add/', views.supplier_create, name='create'),
    path('<int:pk>/edit/', views.supplier_update, name='update'),
    path('<int:pk>/ledger/', views.supplier_ledger, name='ledger'),
    path('<int:pk>/ledger/pdf/', views.download_ledger_pdf, name='ledger_pdf'),
]

