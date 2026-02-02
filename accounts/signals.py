from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import UserProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Automatically create UserProfile when a new User is created"""
    if created:
        UserProfile.objects.get_or_create(user=instance, defaults={'role': 'admin'})


@receiver(post_save, sender=User)
def ensure_user_profile(sender, instance, **kwargs):
    """Ensure existing users have a profile with default role = admin"""
    UserProfile.objects.get_or_create(user=instance, defaults={'role': 'admin'})
