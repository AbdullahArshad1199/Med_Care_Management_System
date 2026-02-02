from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.decorators import role_required
from .models import Customer, CustomerLedger
from .forms import CustomerForm
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
import io
from decimal import Decimal
from django.utils import timezone

@role_required(['admin'])
def customer_list(request):
    customers = Customer.objects.all()
    return render(request, 'customers/customer_list.html', {'customers': customers})

@role_required(['admin'])
def customer_create(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Customer added successfully!")
            return redirect('customers:list')
    else:
        form = CustomerForm()
    return render(request, 'customers/customer_form.html', {'form': form, 'title': 'Add Customer'})

@role_required(['admin'])
def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, "Customer updated successfully!")
            return redirect('customers:list')
    else:
        form = CustomerForm(instance=customer)
    return render(request, 'customers/customer_form.html', {'form': form, 'title': 'Edit Customer'})

@role_required(['admin'])
def customer_ledger(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    ledger_entries = customer.ledger_entries.all().order_by('-date', '-created_at')
    
    if request.method == 'POST':
        amount_str = request.POST.get('amount')
        description = request.POST.get('description', 'Payment Received')
        date = request.POST.get('date')
        
        if amount_str:
            try:
                amount = Decimal(amount_str)
                CustomerLedger.objects.create(
                    customer=customer,
                    date=date if date else timezone.now().date(),
                    description=description,
                    transaction_type='payment',
                    credit=amount,
                    debit=0
                )
                messages.success(request, "Payment added to ledger!")
            except Exception as e:
                messages.error(request, f"Error: {str(e)}")
        return redirect('customers:ledger', pk=pk)

    return render(request, 'customers/ledger.html', {
        'customer': customer,
        'ledger_entries': ledger_entries,
        'today': timezone.now().date()
    })

@role_required(['admin'])
def download_ledger_pdf(request, pk):
    try:
        customer = get_object_or_404(Customer, pk=pk)
        ledger_entries = list(customer.ledger_entries.all().order_by('-date', '-created_at'))
        
        # Calculate totals safely
        total_debit = sum(Decimal(str(entry.debit)) for entry in ledger_entries)
        total_credit = sum(Decimal(str(entry.credit)) for entry in ledger_entries)
        final_balance = customer.get_balance()
        
        template_path = 'customers/ledger_pdf.html'
        context = {
            'customer': customer,
            'ledger_entries': ledger_entries,
            'total_debit': float(total_debit),
            'total_credit': float(total_credit),
            'final_balance': float(final_balance),
            'today': timezone.now(),
        }
        
        template = get_template(template_path)
        html = template.render(context)
        
        result = io.BytesIO()
        pdf = pisa.pisaDocument(io.BytesIO(html.encode("UTF-8")), result)
        
        if not pdf.err:
            pdf_data = result.getvalue()
            if pdf_data and len(pdf_data) > 0:
                response = HttpResponse(pdf_data, content_type='application/pdf')
                filename = f"ledger_{customer.name}_{customer.id}.pdf"
                # Sanitize filename - keep only safe characters
                import re
                filename = re.sub(r'[^\w\-_\.]', '_', filename)
                response['Content-Disposition'] = f'attachment; filename="{filename}"'
                response['Content-Length'] = str(len(pdf_data))
                return response
            else:
                return HttpResponse('Error: PDF data is empty. Please check if there are any ledger entries.', status=400)
        else:
            return HttpResponse(f'Error generating PDF: {str(pdf.err)}', status=400)
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        return HttpResponse(f'An unexpected error occurred: {str(e)}<br><pre>{error_details}</pre>', status=500)
