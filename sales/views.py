from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.utils import timezone
from .models import Sale, SaleItem
from products.models import Product
from customers.models import Customer, CustomerLedger
from accounts.decorators import role_required, role_required_or_guest
from decimal import Decimal

@role_required(['admin'])
def dashboard(request):
    today = timezone.now().date()
    
    # Filter parameters
    date_range = request.GET.get('range', 'today')
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')
    
    start_date = today
    end_date = today
    
    if date_range == 'today':
        start_date = today
        end_date = today
    elif date_range == 'monthly':
        start_date = today.replace(day=1)
        end_date = today
    elif date_range == 'yearly':
        start_date = today.replace(month=1, day=1)
        end_date = today
    elif date_range == 'custom' and start_date_str and end_date_str:
        try:
            start_date = timezone.datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = timezone.datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            pass
            
    # Filtered Sales
    filtered_sales = Sale.objects.filter(created_at__date__gte=start_date, created_at__date__lte=end_date)
    
    # Revenue (Income)
    total_revenue = filtered_sales.aggregate(total=Sum('grand_total'))['total'] or 0
    
    # Sales count (Invoices generated)
    sales_count = filtered_sales.count()
    
    # Profit Calculation for the selected range
    total_profit = 0
    filtered_sale_items = SaleItem.objects.filter(sale__in=filtered_sales)
    for item in filtered_sale_items:
        profit_per_unit = item.unit_price - item.product.purchase_price
        total_profit += profit_per_unit * item.quantity
    
    # Static Stats (Always current)
    low_stock_products = Product.objects.filter(quantity__gt=0, quantity__lte=10)
    out_of_stock_products = Product.objects.filter(quantity=0)
    expired_products = Product.objects.filter(expiry_date__lt=today)
    near_expiry_products = Product.objects.filter(
        expiry_date__gte=today, 
        expiry_date__lte=today + timezone.timedelta(days=30)
    )
    
    context = {
        'selected_range': date_range,
        'start_date': start_date,
        'end_date': end_date,
        'total_revenue': total_revenue,
        'sales_count': sales_count,
        'total_profit': total_profit,
        'low_stock_count': low_stock_products.count(),
        'out_of_stock_count': out_of_stock_products.count(),
        'expired_count': expired_products.count(),
        'near_expiry_count': near_expiry_products.count(),
        'low_stock_products': low_stock_products,
        'out_of_stock_products': out_of_stock_products,
        'expired_products': expired_products,
        'near_expiry_products': near_expiry_products,
        'total_customers': Sale.objects.values('customer_name').distinct().count(),
        'total_products': Product.objects.count(),
        'recent_sales': filtered_sales[:10],
    }
    
    return render(request, 'sales/dashboard.html', context)

import json
from django.http import JsonResponse
from django.db import transaction

@role_required_or_guest(['admin', 'salesman'])
def pos_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            customer_id = data.get('customer_id')
            manual_customer_name = data.get('customer_name')
            items = data.get('items', [])
            discount_val = Decimal(data.get('discount_value', 0))
            discount_type = data.get('discount_type', 'fixed') # 'fixed' or 'percent'
            payment_method = data.get('payment_method', 'cash')
            amount_paid = Decimal(data.get('amount_paid', 0))
            
            if not items:
                return JsonResponse({'error': 'No items in cart'}, status=400)
            
            customer = None
            final_customer_name = "Walking Customer"
            
            if customer_id:
                customer = Customer.objects.get(id=customer_id)
                final_customer_name = customer.name
            elif manual_customer_name:
                final_customer_name = manual_customer_name

            with transaction.atomic():
                # Generate invoice number
                last_sale = Sale.objects.all().order_by('id').last()
                if last_sale:
                    invoice_num = f"INV-{last_sale.id + 1001}"
                else:
                    invoice_num = "INV-1001"
                
                # Preliminary subtotal for discount calculation
                temp_subtotal = 0
                for item in items:
                    p_price = Decimal(str(item.get('price_per_unit'))) if item.get('price_per_unit') else Product.objects.get(id=item['id']).sale_price
                    temp_subtotal += p_price * int(item['quantity'])
                
                # Calculate final discount amount
                final_discount = discount_val
                if discount_type == 'percent':
                    final_discount = (temp_subtotal * discount_val) / 100

                sale = Sale.objects.create(
                    invoice_number=invoice_num,
                    customer=customer,
                    customer_name=final_customer_name,
                    cashier=request.user if request.user.is_authenticated else None,
                    payment_method=payment_method,
                    discount=final_discount,
                    amount_paid=amount_paid
                )
                
                subtotal = 0
                for item in items:
                    product = Product.objects.get(id=item['id'])
                    quantity = int(item['quantity'])
                    
                    if product.quantity < quantity:
                        raise ValueError(f"Insufficient stock for {product.name}")
                    
                    if product.is_expired():
                        raise ValueError(f"{product.name} is expired and cannot be sold")
                    
                    # Use the unit price calculated based on sellType (Loose or Pack)
                    unit_price = Decimal(str(item.get('price_per_unit', product.sale_price)))
                    item_total = unit_price * quantity
                    sold_as_pack = item.get('sold_as_pack', False)
                    pack_quantity = item.get('pack_quantity') if sold_as_pack else None
                    
                    SaleItem.objects.create(
                        sale=sale,
                        product=product,
                        quantity=quantity,
                        unit_price=unit_price,
                        total=item_total,
                        sold_as_pack=sold_as_pack,
                        pack_quantity=pack_quantity
                    )
                    
                    # Reduce stock
                    product.quantity -= quantity
                    product.save()
                    
                    subtotal += item_total
                
                sale.subtotal = subtotal
                sale.save()
                
                # Create Ledger entry if it's a regular customer
                if customer:
                    CustomerLedger.objects.create(
                        customer=customer,
                        date=timezone.now().date(),
                        description=f"Sale Invoice: {invoice_num}",
                        transaction_type='sale',
                        invoice_number=invoice_num,
                        debit=sale.grand_total,
                        credit=sale.amount_paid
                    )
                
                return JsonResponse({
                    'success': True,
                    'invoice_id': sale.id,
                    'message': 'Sale completed successfully!'
                })
                
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

    products = Product.objects.filter(quantity__gt=0, expiry_date__gt=timezone.now().date())
    customers = Customer.objects.all()
    return render(request, 'sales/pos.html', {
        'products': products,
        'customers': customers
    })

@role_required_or_guest(['admin', 'salesman'])
def invoice_detail(request, pk):
    # Allow both authenticated (admin/salesman) and unauthenticated (guest) access for receipts
    sale = get_object_or_404(Sale, pk=pk)
    return render(request, 'sales/invoice.html', {'sale': sale})

@role_required(['admin'])
def sale_history(request):
    sales = Sale.objects.all().order_by('-created_at')
    
    # Search functionality
    query = request.GET.get('q')
    if query:
        sales = sales.filter(
            Q(invoice_number__icontains=query) |
            Q(customer_name__icontains=query)
        )
    
    return render(request, 'sales/sale_history.html', {'sales': sales})
