# backend/apps/subscriptions/models.py

from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid

class SubscriptionPlan(models.Model):
    """Available subscription plans"""
    
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='USDT')
    
    # Duration
    duration_days = models.IntegerField(help_text='Subscription duration in days')
    
    # Features
    features = models.JSONField(
        default=list,
        help_text='List of features included in this plan'
    )
    signals_per_day = models.IntegerField(default=5)
    
    # Telegram
    telegram_group_link = models.URLField(blank=True)
    
    # Display
    is_popular = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    display_order = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'subscription_plans'
        ordering = ['display_order', 'price']
    
    def __str__(self):
        return f"{self.name} - {self.price} {self.currency}"


class Payment(models.Model):
    """Payment transactions"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verifying', 'Verifying'),
        ('confirmed', 'Confirmed'),
        ('failed', 'Failed'),
        ('expired', 'Expired'),
    ]
    
    NETWORK_CHOICES = [
        ('trc20', 'TRON (TRC-20)'),
        ('erc20', 'Ethereum (ERC-20)'),
        ('bep20', 'BSC (BEP-20)'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT, related_name='payments')
    
    # Payment details
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='USDT')
    network = models.CharField(max_length=20, choices=NETWORK_CHOICES, default='trc20')
    
    # Transaction details
    transaction_hash = models.CharField(max_length=255, unique=True, db_index=True)
    from_address = models.CharField(max_length=255, blank=True)
    to_address = models.CharField(max_length=255)
    
    # Status tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    confirmations = models.IntegerField(default=0)
    required_confirmations = models.IntegerField(default=1)
    
    # Verification
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_attempts = models.IntegerField(default=0)
    last_verification_attempt = models.DateTimeField(null=True, blank=True)
    
    # Admin notes
    admin_notes = models.TextField(blank=True)
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_payments'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['transaction_hash']),
            models.Index(fields=['status']),
            models.Index(fields=['user', 'status']),
        ]
    
    def __str__(self):
        return f"Payment {self.id} - {self.user.email} - {self.status}"
    
    def mark_as_confirmed(self):
        """Mark payment as confirmed and activate subscription"""
        if self.status == 'confirmed':
            return
        
        self.status = 'confirmed'
        self.verified_at = timezone.now()
        self.save()
        
        # Activate user subscription
        self.user.activate_subscription(
            plan_type=self.plan.slug,
            duration_days=self.plan.duration_days
        )
        
        # Create subscription record
        Subscription.objects.create(
            user=self.user,
            plan=self.plan,
            payment=self,
            start_date=timezone.now(),
            end_date=self.user.subscription_end,
            status='active'
        )
    
    def mark_as_failed(self, reason=''):
        """Mark payment as failed"""
        self.status = 'failed'
        if reason:
            self.admin_notes = reason
        self.save()


class Subscription(models.Model):
    """Active and historical subscriptions"""
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT)
    payment = models.ForeignKey(Payment, on_delete=models.PROTECT, related_name='subscriptions')
    
    # Dates
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    cancelled_at = models.DateTimeField(null=True, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    auto_renewal = models.BooleanField(default=False)
    
    # Telegram access
    telegram_invite_sent = models.BooleanField(default=False)
    telegram_joined_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'subscriptions'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status', 'end_date']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.plan.name} ({self.status})"
    
    @property
    def is_active(self):
        """Check if subscription is currently active"""
        return (
            self.status == 'active' and
            self.end_date > timezone.now()
        )
    
    @property
    def days_remaining(self):
        """Calculate days remaining"""
        if self.is_active:
            delta = self.end_date - timezone.now()
            return max(0, delta.days)
        return 0
    
    def cancel(self):
        """Cancel subscription"""
        self.status = 'cancelled'
        self.cancelled_at = timezone.now()
        self.save()
        
        # Update user status
        self.user.subscription_status = 'expired'
        self.user.save()


class PaymentWebhook(models.Model):
    """Store webhook data for debugging"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment = models.ForeignKey(
        Payment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='webhooks'
    )
    
    source = models.CharField(max_length=50)  # tron, ethereum, etc.
    event_type = models.CharField(max_length=50)
    payload = models.JSONField()
    
    processed = models.BooleanField(default=False)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'payment_webhooks'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Webhook {self.id} - {self.source} - {self.event_type}"