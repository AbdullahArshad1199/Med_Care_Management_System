from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from products.models import Product
from suppliers.models import Supplier


class Purchase(models.Model):
    """
    Purchase/Stock In model
    """
    invoice_number = models.CharField(max_length=50, unique=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True)
    purchased_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='purchases')
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    grand_total = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['invoice_number']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Purchase #{self.invoice_number}"
    
    def save(self, *args, **kwargs):
        """Auto-calculate grand total"""
        self.grand_total = self.subtotal - self.discount
        super().save(*args, **kwargs)


class PurchaseItem(models.Model):
    """
    Individual items in a purchase
    """
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    total = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    expiry_date = models.DateField(null=True, blank=True)
    batch_number = models.CharField(max_length=100, blank=True)
    
    class Meta:
        ordering = ['id']
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    def save(self, *args, **kwargs):
        """Auto-calculate total, update purchase subtotal, and update product stock"""
        self.total = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        
        # Update purchase subtotal
        self.purchase.subtotal = sum(item.total for item in self.purchase.items.all())
        self.purchase.save()
        
        # Update product stock
        self.product.quantity += self.quantity
        if self.expiry_date:
            self.product.expiry_date = self.expiry_date
        if self.batch_number:
            self.product.batch_number = self.batch_number
        self.product.save()
    
    def delete(self, *args, **kwargs):
        """Update purchase subtotal and product stock when item is deleted"""
        purchase = self.purchase
        # Reduce product stock
        self.product.quantity = max(0, self.product.quantity - self.quantity)
        self.product.save()
        super().delete(*args, **kwargs)
        purchase.subtotal = sum(item.total for item in purchase.items.all())
        purchase.save()
