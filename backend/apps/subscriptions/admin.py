from django.contrib import admin
from .models import SubscriptionPlan, Payment, Subscription, PaymentWebhook

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'currency', 'duration_days', 'is_popular', 'is_active', 'display_order']
    list_filter = ['is_active', 'is_popular']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['display_order', 'price']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'plan', 'amount', 'status', 'network', 'created_at']
    list_filter = ['status', 'network', 'created_at']
    search_fields = ['transaction_hash', 'user__email']
    readonly_fields = ['id', 'created_at', 'updated_at', 'verified_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Info', {'fields': ('id', 'user', 'plan', 'amount', 'currency', 'network')}),
        ('Transaction Details', {'fields': ('transaction_hash', 'from_address', 'to_address')}),
        ('Status', {'fields': ('status', 'confirmations', 'required_confirmations', 'verified_at')}),
        ('Verification', {'fields': ('verification_attempts', 'last_verification_attempt')}),
        ('Admin', {'fields': ('admin_notes', 'processed_by')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )
    
    actions = ['mark_as_confirmed', 'mark_as_failed']
    
    def mark_as_confirmed(self, request, queryset):
        for payment in queryset:
            payment.mark_as_confirmed()
        self.message_user(request, f'{queryset.count()} payments marked as confirmed.')
    mark_as_confirmed.short_description = 'Mark selected payments as confirmed'
    
    def mark_as_failed(self, request, queryset):
        for payment in queryset:
            payment.mark_as_failed('Manually marked as failed by admin')
        self.message_user(request, f'{queryset.count()} payments marked as failed.')
    mark_as_failed.short_description = 'Mark selected payments as failed'

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'plan', 'status', 'start_date', 'end_date', 'days_remaining']
    list_filter = ['status', 'plan', 'created_at']
    search_fields = ['user__email']
    readonly_fields = ['id', 'created_at', 'updated_at', 'days_remaining']
    ordering = ['-created_at']

@admin.register(PaymentWebhook)
class PaymentWebhookAdmin(admin.ModelAdmin):
    list_display = ['id', 'source', 'event_type', 'processed', 'created_at']
    list_filter = ['source', 'processed', 'created_at']
    readonly_fields = ['id', 'created_at']
    ordering = ['-created_at']