from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserProfile

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'full_name', 'subscription_status', 'is_subscribed', 'created_at', 'is_active']
    list_filter = ['subscription_status', 'is_active', 'is_staff', 'created_at']
    search_fields = ['email', 'first_name', 'last_name']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone_number', 'country')}),
        ('Subscription', {'fields': ('subscription_status', 'subscription_start', 'subscription_end')}),
        ('Telegram', {'fields': ('telegram_username', 'telegram_user_id', 'telegram_invite_sent')}),
        ('Referral', {'fields': ('referral_code', 'referred_by')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'created_at', 'updated_at')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )
    
    readonly_fields = ['created_at', 'updated_at', 'last_login']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'trading_experience', 'total_trades', 'win_rate', 'total_profit']
    list_filter = ['trading_experience']
    search_fields = ['user__email']
    readonly_fields = ['created_at', 'updated_at']