from django.urls import path
from . import views

app_name = 'sales'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('pos/', views.pos_view, name='pos'),
    path('invoice/<int:pk>/', views.invoice_detail, name='invoice_detail'),
    path('history/', views.sale_history, name='sale_history'),
]

