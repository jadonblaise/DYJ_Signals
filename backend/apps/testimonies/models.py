# backend/apps/testimonials/models.py

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator

class Testimonial(models.Model):
    """User testimonials and success stories"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='testimonials'
    )
    
    # Content
    title = models.CharField(max_length=200, blank=True)
    content = models.TextField(max_length=1000)
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5
    )
    
    # Trading results
    profit_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Profit in USD'
    )
    time_period = models.CharField(
        max_length=50,
        blank=True,
        help_text='e.g., "3 months", "2 weeks"'
    )
    
    # Verification
    screenshot = models.ImageField(
        upload_to='testimonials/',
        blank=True,
        null=True,
        help_text='Screenshot of trading results'
    )
    is_verified = models.BooleanField(default=False)
    
    # Status and display
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_featured = models.BooleanField(default=False)
    display_order = models.IntegerField(default=0)
    
    # Admin review
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_testimonials'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    admin_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'testimonials'
        ordering = ['-is_featured', 'display_order', '-created_at']
        indexes = [
            models.Index(fields=['status', 'is_featured']),
        ]
    
    def __str__(self):
        return f"Testimonial by {self.user.email} - {self.rating}★"