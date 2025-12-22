from django.contrib import admin
from django.utils import timezone
from .models import Testimonial

@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['user', 'rating', 'profit_amount', 'time_period', 'status', 'is_featured', 'created_at']
    list_filter = ['status', 'is_featured', 'is_verified', 'rating', 'created_at']
    search_fields = ['user__email', 'content']
    readonly_fields = ['created_at', 'updated_at', 'reviewed_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('User & Content', {'fields': ('user', 'title', 'content', 'rating')}),
        ('Trading Results', {'fields': ('profit_amount', 'time_period', 'screenshot')}),
        ('Status', {'fields': ('status', 'is_verified', 'is_featured', 'display_order')}),
        ('Review', {'fields': ('reviewed_by', 'reviewed_at', 'admin_notes')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )
    
    actions = ['approve_testimonials', 'reject_testimonials', 'feature_testimonials']
    
    def approve_testimonials(self, request, queryset):
        queryset.update(
            status='approved',
            reviewed_by=request.user,
            reviewed_at=timezone.now()
        )
        self.message_user(request, f'{queryset.count()} testimonials approved.')
    approve_testimonials.short_description = 'Approve selected testimonials'
    
    def reject_testimonials(self, request, queryset):
        queryset.update(
            status='rejected',
            reviewed_by=request.user,
            reviewed_at=timezone.now()
        )
        self.message_user(request, f'{queryset.count()} testimonials rejected.')
    reject_testimonials.short_description = 'Reject selected testimonials'
    
    def feature_testimonials(self, request, queryset):
        queryset.update(is_featured=True)
        self.message_user(request, f'{queryset.count()} testimonials featured.')
    feature_testimonials.short_description = 'Feature selected testimonials'