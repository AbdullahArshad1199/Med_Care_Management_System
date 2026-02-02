from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.decorators import role_required
from .models import Supplier, SupplierLedger
from .forms import SupplierForm
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
import io
from decimal import Decimal
from django.utils import timezone
from products.models import Product
from django.db import transaction

@role_required(['admin'])
def supplier_list(request):
    suppliers = Supplier.objects.all()
    return render(request, 'suppliers/supplier_list.html', {'suppliers': suppliers})

@role_required(['admin'])
def supplier_create(request):
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Supplier added!")
            return redirect('suppliers:list')
    else:
        form = SupplierForm()
    return render(request, 'suppliers/supplier_form.html', {'form': form, 'title': 'Add Supplier'})

@role_required(['admin'])
def supplier_update(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            messages.success(request, "Supplier updated!")
            return redirect('suppliers:list')
    else:
        form = SupplierForm(instance=supplier)
    return render(request, 'suppliers/supplier_form.html', {'form': form, 'title': 'Edit Supplier'})

@role_required(['admin'])
def supplier_ledger(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    ledger_entries = supplier.ledger_entries.all().order_by('-date', '-created_at')
    products = Product.objects.all()
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'payment':
            # Add a payment entry
            amount_str = request.POST.get('amount')
            description = request.POST.get('description', 'Payment Made')
            date = request.POST.get('date')
            
            if amount_str:
                try:
                    amount = Decimal(amount_str)
                    SupplierLedger.objects.create(
                        supplier=supplier,
                        date=date if date else None,
                        description=description,
                        transaction_type='payment',
                        credit=amount,
                        debit=0
                    )
                    messages.success(request, "Payment added to ledger!")
                except Exception as e:
                    messages.error(request, f"Error: {str(e)}")
        
        elif action == 'purchase':
            product_id = request.POST.get('product')
            quantity_str = request.POST.get('quantity')
            overall_price_str = request.POST.get('overall_price')
            purchase_type = request.POST.get('purchase_type', 'unit')  # 'unit' or 'pack'
            invoice_num = request.POST.get('invoice_number')
            date = request.POST.get('date')
            
            try:
                with transaction.atomic():
                    product = Product.objects.get(id=product_id)
                    quantity = int(quantity_str)
                    total_cost = Decimal(overall_price_str)
                    
                    # Calculate total units to add to stock
                    if purchase_type == 'pack':
                        total_units = quantity * product.units_per_pack
                        description = f"Purchase: {product.name} ({quantity} Pack{'s' if quantity > 1 else ''} = {total_units} units)"
                    else:
                        total_units = quantity
                        description = f"Purchase: {product.name} ({quantity} unit{'s' if quantity > 1 else ''})"
                    
                    # Create Ledger Entry (Debit)
                    SupplierLedger.objects.create(
                        supplier=supplier,
                        date=date if date else None,
                        description=description,
                        transaction_type='purchase',
                        invoice_number=invoice_num,
                        debit=total_cost,
                        credit=0
                    )
                    
                    # Update stock
                    product.quantity += total_units
                    product.save()
                    
                    messages.success(request, f"Stock updated for {product.name} (+{total_units} units) and debit (Rs. {total_cost}) added to ledger!")
            except Exception as e:
                messages.error(request, f"Error: {str(e)}")

        return redirect('suppliers:ledger', pk=pk)

    return render(request, 'suppliers/ledger.html', {
        'supplier': supplier,
        'ledger_entries': ledger_entries,
        'products': products,
        'today': timezone.now().date()
    })

@role_required(['admin'])
def download_ledger_pdf(request, pk):
    try:
        supplier = get_object_or_404(Supplier, pk=pk)
        ledger_entries = supplier.ledger_entries.all().order_by('-date', '-created_at')
        
        template_path = 'suppliers/ledger_pdf.html'
        context = {
            'supplier': supplier,
            'ledger_entries': ledger_entries,
            'total_debit': sum(e.debit for e in ledger_entries),
            'total_credit': sum(e.credit for e in ledger_entries),
            'final_balance': supplier.get_balance(),
            'today': timezone.now(),
        }
        
        template = get_template(template_path)
        html = template.render(context)
        
        result = io.BytesIO()
        pdf = pisa.pisaDocument(io.BytesIO(html.encode("UTF-8")), result)
        
        if not pdf.err:
            response = HttpResponse(result.getvalue(), content_type='application/pdf')
            # Sanitize filename: remove spaces and special characters
            filename = f"ledger_{supplier.name}_{supplier.id}.pdf".replace(" ", "_")
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response
        else:
            return HttpResponse(f'Error generating PDF: {pdf.err}', status=400)
    except Exception as e:
        return HttpResponse(f'An unexpected error occurred: {str(e)}', status=500)
