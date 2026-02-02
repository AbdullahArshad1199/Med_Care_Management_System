# Generated migration for RBAC update

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        # Add updated_at field
        migrations.AddField(
            model_name='userprofile',
            name='updated_at',
            field=models.DateTimeField(auto_now=True),
        ),
        # Update role choices and default
        migrations.AlterField(
            model_name='userprofile',
            name='role',
            field=models.CharField(
                choices=[('admin', 'Admin'), ('salesman', 'Salesman')],
                default='admin',
                max_length=20
            ),
        ),
        # Data migration: Update existing profiles to admin role
        migrations.RunPython(
            code=lambda apps, schema_editor: apps.get_model('accounts', 'UserProfile').objects.all().update(role='admin'),
            reverse_code=migrations.RunPython.noop,
        ),
    ]
