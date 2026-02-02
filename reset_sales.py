from django.db import connection

def reset_sales():
    with connection.cursor() as cursor:
        cursor.execute("DROP TABLE IF EXISTS sales_saleitem")
        cursor.execute("DROP TABLE IF EXISTS sales_sale")
        cursor.execute("DELETE FROM django_migrations WHERE app='sales'")
    print("Sales app database reset successfully.")

if __name__ == "__main__":
    import os
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medcare.settings')
    django.setup()
    reset_sales()

