from django.db import models


class Supplier(models.Model):
    """
    Supplier model for managing suppliers
    """
    name = models.CharField(max_length=200)
    company = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.company or 'N/A'}"
    
    def get_total_purchases(self):
        """Get total number of purchase invoices from this supplier"""
        from inventory.models import Purchase
        return Purchase.objects.filter(supplier=self).count()
    
    def get_total_amount(self):
        """Get total purchase amount from this supplier"""
        from inventory.models import Purchase
        purchases = Purchase.objects.filter(supplier=self)
        return sum(purchase.grand_total for purchase in purchases)

    def get_balance(self):
        """Get current balance (Total Debit - Total Credit)"""
        ledger = SupplierLedger.objects.filter(supplier=self)
        total_debit = sum(entry.debit for entry in ledger)
        total_credit = sum(entry.credit for entry in ledger)
        return total_debit - total_credit


class SupplierLedger(models.Model):
    """
    Ledger to track supplier transactions (Credit/Debit)
    """
    TRANSACTION_TYPES = [
        ('purchase', 'Purchase Bill'),
        ('payment', 'Payment Made'),
        ('return', 'Purchase Return'),
    ]
    
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='ledger_entries')
    date = models.DateField(default=models.functions.Now())
    description = models.CharField(max_length=255)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    invoice_number = models.CharField(max_length=50, blank=True, null=True) # Link to purchase invoice
    debit = models.DecimalField(max_digits=12, decimal_places=2, default=0) # Amount we owe (Bill)
    credit = models.DecimalField(max_digits=12, decimal_places=2, default=0) # Amount we paid
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0) # Running balance
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date', 'created_at']

    def __str__(self):
        return f"{self.supplier.name} - {self.transaction_type} - {self.date}"

    def save(self, *args, **kwargs):
        """Calculate running balance before saving"""
        # Note: In a high-concurrency app, this should be handled more robustly
        last_entry = SupplierLedger.objects.filter(supplier=self.supplier).order_by('-date', '-created_at').first()
        from decimal import Decimal
        prev_balance = last_entry.balance if last_entry else Decimal('0')
        self.debit = Decimal(str(self.debit or 0))
        self.credit = Decimal(str(self.credit or 0))
        self.balance = prev_balance + self.debit - self.credit
        super().save(*args, **kwargs)