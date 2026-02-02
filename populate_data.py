"""
Script to clear existing dummy data and populate fresh data
Run with: python manage.py shell < populate_data.py
Or: python manage.py shell
Then: exec(open('populate_data.py').read())
"""

import os
import django
from datetime import date, timedelta
from decimal import Decimal
import random

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medcare.settings')
django.setup()

from products.models import Category, Product
from suppliers.models import Supplier, SupplierLedger
from customers.models import Customer, CustomerLedger
from sales.models import Sale, SaleItem
from django.contrib.auth.models import User
from django.utils import timezone

def clear_data():
    """Clear all existing data"""
    print("Clearing existing data...")
    
    # Clear sales data
    SaleItem.objects.all().delete()
    Sale.objects.all().delete()
    print("✓ Cleared sales data")
    
    # Clear customer ledgers
    CustomerLedger.objects.all().delete()
    Customer.objects.all().delete()
    print("✓ Cleared customer data")
    
    # Clear supplier ledgers
    SupplierLedger.objects.all().delete()
    Supplier.objects.all().delete()
    print("✓ Cleared supplier data")
    
    # Clear products
    Product.objects.all().delete()
    Category.objects.all().delete()
    print("✓ Cleared product data")
    
    print("\nAll data cleared successfully!\n")

def create_categories():
    """Create medicine categories"""
    categories_data = [
        {"name": "Antibiotics", "description": "Antibacterial medicines"},
        {"name": "Pain Relief", "description": "Painkillers and analgesics"},
        {"name": "Fever & Cold", "description": "Medicines for fever and cold"},
        {"name": "Vitamins", "description": "Vitamin supplements"},
        {"name": "Digestive", "description": "Digestive system medicines"},
        {"name": "Cardiac", "description": "Heart and cardiovascular medicines"},
        {"name": "Diabetes", "description": "Diabetes management medicines"},
        {"name": "Skin Care", "description": "Dermatological products"},
    ]
    
    categories = []
    for cat_data in categories_data:
        cat, created = Category.objects.get_or_create(name=cat_data["name"], defaults=cat_data)
        categories.append(cat)
        print(f"✓ Created category: {cat.name}")
    
    return categories

def create_products(categories):
    """Create medicines/products"""
    products_data = [
        # Antibiotics
        {"name": "Amoxicillin 500mg", "category": "Antibiotics", "company": "GlaxoSmithKline", 
         "purchase_price": 150, "sale_price": 200, "units_per_pack": 10, "pack_sale_price": 1800, "quantity": 500},
        {"name": "Azithromycin 250mg", "category": "Antibiotics", "company": "Pfizer", 
         "purchase_price": 200, "sale_price": 280, "units_per_pack": 6, "pack_sale_price": 1500, "quantity": 300},
        {"name": "Ciprofloxacin 500mg", "category": "Antibiotics", "company": "Bayer", 
         "purchase_price": 180, "sale_price": 250, "units_per_pack": 10, "pack_sale_price": 2200, "quantity": 400},
        
        # Pain Relief
        {"name": "Panadol 500mg", "category": "Pain Relief", "company": "GSK", 
         "purchase_price": 50, "sale_price": 80, "units_per_pack": 20, "pack_sale_price": 1400, "quantity": 1000},
        {"name": "Brufen 400mg", "category": "Pain Relief", "company": "Abbott", 
         "purchase_price": 60, "sale_price": 90, "units_per_pack": 10, "pack_sale_price": 800, "quantity": 800},
        {"name": "Aspirin 75mg", "category": "Pain Relief", "company": "Bayer", 
         "purchase_price": 40, "sale_price": 60, "units_per_pack": 30, "pack_sale_price": 1500, "quantity": 600},
        {"name": "Disprin", "category": "Pain Relief", "company": "Reckitt", 
         "purchase_price": 45, "sale_price": 70, "units_per_pack": 10, "pack_sale_price": 650, "quantity": 500},
        
        # Fever & Cold
        {"name": "Paracetamol 500mg", "category": "Fever & Cold", "company": "Getz Pharma", 
         "purchase_price": 30, "sale_price": 50, "units_per_pack": 20, "pack_sale_price": 900, "quantity": 1200},
        {"name": "Coldrex", "category": "Fever & Cold", "company": "GSK", 
         "purchase_price": 120, "sale_price": 180, "units_per_pack": 10, "pack_sale_price": 1600, "quantity": 300},
        {"name": "Tylenol", "category": "Fever & Cold", "company": "Johnson & Johnson", 
         "purchase_price": 100, "sale_price": 150, "units_per_pack": 12, "pack_sale_price": 1600, "quantity": 400},
        
        # Vitamins
        {"name": "Vitamin D3 1000IU", "category": "Vitamins", "company": "Nature's Bounty", 
         "purchase_price": 200, "sale_price": 300, "units_per_pack": 30, "pack_sale_price": 8000, "quantity": 200},
        {"name": "Vitamin C 1000mg", "category": "Vitamins", "company": "Nature Made", 
         "purchase_price": 150, "sale_price": 250, "units_per_pack": 30, "pack_sale_price": 6500, "quantity": 250},
        {"name": "Multivitamin", "category": "Vitamins", "company": "Centrum", 
         "purchase_price": 300, "sale_price": 450, "units_per_pack": 30, "pack_sale_price": 12000, "quantity": 150},
        
        # Digestive
        {"name": "Omeprazole 20mg", "category": "Digestive", "company": "AstraZeneca", 
         "purchase_price": 80, "sale_price": 120, "units_per_pack": 14, "pack_sale_price": 1500, "quantity": 350},
        {"name": "Pantoprazole 40mg", "category": "Digestive", "company": "Pfizer", 
         "purchase_price": 100, "sale_price": 150, "units_per_pack": 14, "pack_sale_price": 1900, "quantity": 300},
        {"name": "Digene", "category": "Digestive", "company": "Abbott", 
         "purchase_price": 70, "sale_price": 100, "units_per_pack": 10, "pack_sale_price": 900, "quantity": 400},
        
        # Cardiac
        {"name": "Atorvastatin 20mg", "category": "Cardiac", "company": "Pfizer", 
         "purchase_price": 250, "sale_price": 350, "units_per_pack": 10, "pack_sale_price": 3200, "quantity": 200},
        {"name": "Amlodipine 5mg", "category": "Cardiac", "company": "Pfizer", 
         "purchase_price": 120, "sale_price": 180, "units_per_pack": 10, "pack_sale_price": 1600, "quantity": 250},
        
        # Diabetes
        {"name": "Metformin 500mg", "category": "Diabetes", "company": "Merck", 
         "purchase_price": 100, "sale_price": 150, "units_per_pack": 10, "pack_sale_price": 1400, "quantity": 400},
        {"name": "Glibenclamide 5mg", "category": "Diabetes", "company": "Sanofi", 
         "purchase_price": 80, "sale_price": 120, "units_per_pack": 10, "pack_sale_price": 1100, "quantity": 300},
        
        # Skin Care
        {"name": "Betnovate Cream", "category": "Skin Care", "company": "GSK", 
         "purchase_price": 150, "sale_price": 220, "units_per_pack": 1, "pack_sale_price": 220, "quantity": 100},
        {"name": "Hydrocortisone Cream", "category": "Skin Care", "company": "Pfizer", 
         "purchase_price": 120, "sale_price": 180, "units_per_pack": 1, "pack_sale_price": 180, "quantity": 150},
    ]
    
    category_map = {cat.name: cat for cat in categories}
    today = date.today()
    
    products = []
    for prod_data in products_data:
        category_name = prod_data.pop("category")
        category = category_map.get(category_name)
        
        # Generate batch number
        batch = f"BATCH{random.randint(1000, 9999)}"
        
        # Generate expiry date (6 months to 2 years from now)
        months_ahead = random.randint(6, 24)
        expiry = today + timedelta(days=months_ahead * 30)
        
        product = Product.objects.create(
            name=prod_data["name"],
            category=category,
            company=prod_data["company"],
            batch_number=batch,
            purchase_price=Decimal(str(prod_data["purchase_price"])),
            sale_price=Decimal(str(prod_data["sale_price"])),
            units_per_pack=prod_data["units_per_pack"],
            pack_sale_price=Decimal(str(prod_data["pack_sale_price"])) if prod_data.get("pack_sale_price") else None,
            quantity=prod_data["quantity"],
            expiry_date=expiry,
            low_stock_threshold=10
        )
        products.append(product)
        print(f"✓ Created product: {product.name} (Stock: {product.quantity}, Pack: {product.units_per_pack} units)")
    
    return products

def create_suppliers():
    """Create suppliers"""
    suppliers_data = [
        {"name": "MediCorp Pharmaceuticals", "phone": "+92-300-1111111", "email": "info@medicorp.com", 
         "address": "123 Industrial Area, Karachi"},
        {"name": "HealthPlus Distributors", "phone": "+92-300-2222222", "email": "sales@healthplus.com", 
         "address": "456 Commercial Street, Lahore"},
        {"name": "PharmaLink Solutions", "phone": "+92-300-3333333", "email": "contact@pharmalink.com", 
         "address": "789 Business District, Islamabad"},
        {"name": "Global Medical Supplies", "phone": "+92-300-4444444", "email": "orders@globalmed.com", 
         "address": "321 Trade Center, Faisalabad"},
    ]
    
    suppliers = []
    for sup_data in suppliers_data:
        supplier = Supplier.objects.create(**sup_data)
        suppliers.append(supplier)
        print(f"✓ Created supplier: {supplier.name}")
    
    return suppliers

def create_customers():
    """Create regular customers"""
    customers_data = [
        {"name": "Ahmed Ali", "phone": "03001234567", "email": "ahmed.ali@email.com", 
         "address": "House 123, Street 5, Karachi"},
        {"name": "Fatima Khan", "phone": "03001234568", "email": "fatima.khan@email.com", 
         "address": "House 456, Street 10, Lahore"},
        {"name": "Hassan Malik", "phone": "03001234569", "email": "hassan.malik@email.com", 
         "address": "House 789, Street 15, Islamabad"},
        {"name": "Ayesha Sheikh", "phone": "03001234570", "email": "ayesha.sheikh@email.com", 
         "address": "House 321, Street 20, Faisalabad"},
        {"name": "Bilal Ahmed", "phone": "03001234571", "email": "bilal.ahmed@email.com", 
         "address": "House 654, Street 25, Rawalpindi"},
    ]
    
    customers = []
    for cust_data in customers_data:
        customer = Customer.objects.create(**cust_data)
        customers.append(customer)
        print(f"✓ Created customer: {customer.name}")
    
    return customers

def main():
    print("=" * 60)
    print("POPULATING DATABASE WITH FRESH DUMMY DATA")
    print("=" * 60)
    print()
    
    # Clear existing data
    clear_data()
    
    # Create categories
    print("\nCreating categories...")
    categories = create_categories()
    
    # Create products
    print("\nCreating products...")
    products = create_products(categories)
    
    # Create suppliers
    print("\nCreating suppliers...")
    suppliers = create_suppliers()
    
    # Create customers
    print("\nCreating customers...")
    customers = create_customers()
    
    print("\n" + "=" * 60)
    print("DATA POPULATION COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print(f"\nSummary:")
    print(f"  - Categories: {len(categories)}")
    print(f"  - Products: {len(products)}")
    print(f"  - Suppliers: {len(suppliers)}")
    print(f"  - Customers: {len(customers)}")
    print("\nYou can now use the POS system with fresh data!")

if __name__ == "__main__":
    main()

