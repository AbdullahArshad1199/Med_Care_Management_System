from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.decorators import role_required
from .models import Purchase, PurchaseItem
from products.models import Product
from suppliers.models import Supplier, SupplierLedger
from django.db import transaction
from decimal import Decimal

@role_required(['admin'])
def stock_report(request):
    products = Product.objects.all()
    return render(request, 'inventory/stock_report.html', {'products': products})
