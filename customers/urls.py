from django.urls import path
from . import views

app_name = 'customers'

urlpatterns = [
    path('', views.customer_list, name='list'),
    path('add/', views.customer_create, name='create'),
    path('<int:pk>/edit/', views.customer_update, name='update'),
    path('<int:pk>/ledger/', views.customer_ledger, name='ledger'),
    path('<int:pk>/ledger/pdf/', views.download_ledger_pdf, name='ledger_pdf'),
]

