# backend/apps/users/models.py

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone

class UserManager(BaseUserManager):
    """Custom user manager for email-based authentication"""
    
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Users must have an email address')
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True')
        
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Custom User model with subscription tracking"""
    
    username = None  # Remove username field
    email = models.EmailField(unique=True, db_index=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    
    # Subscription fields
    subscription_status = models.CharField(
        max_length=20,
        choices=[
            ('none', 'No Subscription'),
            ('basic', 'Basic'),
            ('premium', 'Premium'),
            ('elite', 'Elite'),
            ('expired', 'Expired'),
        ],
        default='none'
    )
    subscription_start = models.DateTimeField(null=True, blank=True)
    subscription_end = models.DateTimeField(null=True, blank=True)
    
    # Telegram integration
    telegram_username = models.CharField(max_length=100, blank=True)
    telegram_user_id = models.CharField(max_length=50, blank=True)
    telegram_invite_sent = models.BooleanField(default=False)
    
    # Additional fields
    phone_number = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)
    referral_code = models.CharField(max_length=20, unique=True, blank=True)
    referred_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='referrals'
    )
    
    # Tracking
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    
    class Meta:
        db_table = 'users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['subscription_status']),
            models.Index(fields=['referral_code']),
        ]
    
    def __str__(self):
        return self.email
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.email
    
    @property
    def is_subscribed(self):
        """Check if user has an active subscription"""
        if self.subscription_status in ['basic', 'premium', 'elite']:
            if self.subscription_end and self.subscription_end > timezone.now():
                return True
        return False
    
    @property
    def days_remaining(self):
        """Calculate days remaining in subscription"""
        if self.subscription_end and self.is_subscribed:
            delta = self.subscription_end - timezone.now()
            return max(0, delta.days)
        return 0
    
    def activate_subscription(self, plan_type, duration_days):
        """Activate or extend user subscription"""
        from datetime import timedelta
        
        self.subscription_status = plan_type
        now = timezone.now()
        
        if self.subscription_end and self.subscription_end > now:
            # Extend existing subscription
            self.subscription_end += timedelta(days=duration_days)
        else:
            # New subscription
            self.subscription_start = now
            self.subscription_end = now + timedelta(days=duration_days)
        
        self.save()
    
    def deactivate_subscription(self):
        """Deactivate user subscription"""
        self.subscription_status = 'expired'
        self.save()


class UserProfile(models.Model):
    """Extended user profile information"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Trading experience
    trading_experience = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
            ('expert', 'Expert'),
        ],
        default='beginner'
    )
    
    # Preferences
    preferred_exchanges = models.JSONField(default=list, blank=True)
    trading_pairs = models.JSONField(default=list, blank=True)
    notification_preferences = models.JSONField(
        default=dict,
        blank=True,
        help_text='Email, Telegram, SMS notification settings'
    )
    
    # Statistics
    total_trades = models.IntegerField(default=0)
    profitable_trades = models.IntegerField(default=0)
    total_profit = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    
    # Settings
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True, max_length=500)
    timezone = models.CharField(max_length=50, default='UTC')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_profiles'
    
    def __str__(self):
        return f"Profile of {self.user.email}"
    
    @property
    def win_rate(self):
        """Calculate win rate percentage"""
        if self.total_trades > 0:
            return round((self.profitable_trades / self.total_trades) * 100, 2)
        return 0