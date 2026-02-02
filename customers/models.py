from django.db import models
from django.db.models import functions
from decimal import Decimal

class Customer(models.Model):
    """
    Model for managing regular customers
    """
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=15, unique=True)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.phone})"

    def get_balance(self):
        """Get current balance (Total Debit - Total Credit)"""
        ledger = list(self.ledger_entries.all())
        total_debit = sum(Decimal(str(entry.debit)) for entry in ledger)
        total_credit = sum(Decimal(str(entry.credit)) for entry in ledger)
        return total_debit - total_credit

class CustomerLedger(models.Model):
    """
    Ledger to track customer transactions (Credit/Debit)
    """
    TRANSACTION_TYPES = [
        ('sale', 'Sale Invoice'),
        ('payment', 'Payment Received'),
        ('return', 'Sales Return'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='ledger_entries')
    date = models.DateField(default=functions.Now())
    description = models.CharField(max_length=255)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    invoice_number = models.CharField(max_length=50, blank=True, null=True)
    debit = models.DecimalField(max_digits=12, decimal_places=2, default=0) # Amount they owe us (Bill)
    credit = models.DecimalField(max_digits=12, decimal_places=2, default=0) # Amount they paid us
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0) # Running balance
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date', 'created_at']

    def __str__(self):
        return f"{self.customer.name} - {self.transaction_type} - {self.date}"

    def save(self, *args, **kwargs):
        """Calculate running balance before saving"""
        last_entry = CustomerLedger.objects.filter(customer=self.customer).order_by('-date', '-created_at').first()
        prev_balance = last_entry.balance if last_entry else Decimal('0')
        self.debit = Decimal(str(self.debit or 0))
        self.credit = Decimal(str(self.credit or 0))
        self.balance = prev_balance + self.debit - self.credit
        super().save(*args, **kwargs)
