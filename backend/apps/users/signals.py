# Create user profile automatically when user is created

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, UserProfile
import random
import string

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create UserProfile when User is created"""
    if created:
        UserProfile.objects.create(user=instance)
        
        # Generate referral code if not exists
        if not instance.referral_code:
            instance.referral_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            instance.save()

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save UserProfile when User is saved"""
    if hasattr(instance, 'profile'):
        instance.profile.save()
