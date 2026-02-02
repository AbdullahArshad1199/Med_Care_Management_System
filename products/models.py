from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class Category(models.Model):
    """Medicine categories"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Medicine/Product model with all required fields
    """
    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    company = models.CharField(max_length=200, blank=True)
    batch_number = models.CharField(max_length=100, blank=True)
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    sale_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    
    # Pack configuration
    units_per_pack = models.IntegerField(default=1, validators=[MinValueValidator(1)], help_text="Number of tablets/units in one full pack")
    pack_sale_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], null=True, blank=True, help_text="Special price for a full pack. If blank, it will be calculated as unit_price * units_per_pack")
    
    quantity = models.IntegerField(default=0, validators=[MinValueValidator(0)]) # Total individual units in stock (tablets)
    expiry_date = models.DateField(null=True, blank=True)
    low_stock_threshold = models.IntegerField(default=10, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['expiry_date']),
        ]
    
    def __str__(self):
        return self.name
    
    def is_expired(self):
        """Check if medicine is expired"""
        if self.expiry_date:
            return self.expiry_date < timezone.now().date()
        return False
    
    def is_low_stock(self):
        """Check if stock is below threshold"""
        return self.quantity <= self.low_stock_threshold
    
    def is_near_expiry(self, days=30):
        """Check if medicine is near expiry (within specified days)"""
        if self.expiry_date:
            today = timezone.now().date()
            days_until_expiry = (self.expiry_date - today).days
            return 0 <= days_until_expiry <= days
        return False
    
    def can_sell(self):
        """Check if medicine can be sold (not expired and in stock)"""
        return not self.is_expired() and self.quantity > 0
