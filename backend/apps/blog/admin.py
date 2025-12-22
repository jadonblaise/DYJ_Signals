from django.contrib import admin
from django.utils import timezone
from .models import BlogCategory, BlogPost, BlogComment

@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'created_at']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']

@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'author', 'status', 'view_count', 'is_featured', 'published_at']
    list_filter = ['status', 'category', 'is_featured', 'created_at']
    search_fields = ['title', 'content']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['view_count', 'created_at', 'updated_at', 'reading_time']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Content', {'fields': ('title', 'slug', 'excerpt', 'content', 'category', 'tags')}),
        ('Media', {'fields': ('featured_image', 'featured_image_alt')}),
        ('SEO', {'fields': ('meta_title', 'meta_description', 'keywords')}),
        ('Publishing', {'fields': ('author', 'status', 'is_featured', 'published_at')}),
        ('Stats', {'fields': ('view_count', 'reading_time')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )
    
    actions = ['publish_posts', 'unpublish_posts']
    
    def publish_posts(self, request, queryset):
        queryset.update(status='published', published_at=timezone.now())
        self.message_user(request, f'{queryset.count()} posts published.')
    publish_posts.short_description = 'Publish selected posts'
    
    def unpublish_posts(self, request, queryset):
        queryset.update(status='draft')
        self.message_user(request, f'{queryset.count()} posts unpublished.')
    unpublish_posts.short_description = 'Unpublish selected posts'

@admin.register(BlogComment)
class BlogCommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'is_approved', 'is_flagged', 'created_at']
    list_filter = ['is_approved', 'is_flagged', 'created_at']
    search_fields = ['user__email', 'content', 'post__title']
    ordering = ['-created_at']