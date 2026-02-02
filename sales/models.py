from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from products.models import Product


class Sale(models.Model):
    """
    Sale/Invoice model
    """
    PAYMENT_METHODS = [
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('online', 'Online'),
    ]
    
    invoice_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey('customers.Customer', on_delete=models.SET_NULL, null=True, blank=True, related_name='sales')
    customer_name = models.CharField(max_length=200, blank=True, null=True, default="Walking Customer")
    cashier = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='sales')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default='cash')
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    grand_total = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    balance_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['invoice_number']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Invoice #{self.invoice_number}"
    
    def save(self, *args, **kwargs):
        """Auto-calculate grand total and balance"""
        self.grand_total = self.subtotal - self.discount
        # If amount_paid is not set or is 0, and it's a new sale, default to fully paid
        if not self.pk and (self.amount_paid is None or self.amount_paid == 0):
            self.amount_paid = self.grand_total
        
        self.balance_amount = self.grand_total - self.amount_paid
        super().save(*args, **kwargs)


class SaleItem(models.Model):
    """
    Individual items in a sale
    """
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])  # Total units (tablets)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    total = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    sold_as_pack = models.BooleanField(default=False)  # True if sold as pack, False if sold as unit
    pack_quantity = models.IntegerField(null=True, blank=True)  # Number of packs if sold_as_pack is True
    
    class Meta:
        ordering = ['id']
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    def get_display_quantity(self):
        """Get the display quantity for invoice (pack or unit count)"""
        if self.sold_as_pack:
            if self.pack_quantity:
                return f"{self.pack_quantity} Pack{'s' if self.pack_quantity > 1 else ''}"
            else:
                # Calculate packs from total units (for backward compatibility)
                packs = self.quantity // self.product.units_per_pack if self.product.units_per_pack > 0 else 0
                return f"{packs} Pack{'s' if packs > 1 else ''}"
        else:
            return str(self.quantity)
    
    def save(self, *args, **kwargs):
        """Auto-calculate total and update sale subtotal"""
        self.total = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        # Update sale subtotal
        self.sale.subtotal = sum(item.total for item in self.sale.items.all())
        self.sale.save()
    
    def delete(self, *args, **kwargs):
        """Update sale subtotal when item is deleted"""
        sale = self.sale
        super().delete(*args, **kwargs)
        sale.subtotal = sum(item.total for item in sale.items.all())
        sale.save()
