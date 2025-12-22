# ============================================
# backend/apps/blog/urls.py
# ============================================

from django.urls import path
from .views import (
    BlogCategoryListView,
    BlogPostListView,
    BlogPostDetailView,
    CreateBlogPostView,
    UpdateBlogPostView,
    DeleteBlogPostView,
    CreateCommentView,
    PostCommentsView,
    UpdateCommentView,
    DeleteCommentView,
    blog_stats
)

app_name = 'blog'

urlpatterns = [
    # Categories
    path('categories/', BlogCategoryListView.as_view(), name='category-list'),
    
    # Blog posts
    path('posts/', BlogPostListView.as_view(), name='post-list'),
    path('posts/<slug:slug>/', BlogPostDetailView.as_view(), name='post-detail'),
    path('posts/create/', CreateBlogPostView.as_view(), name='create-post'),
    path('posts/<slug:slug>/update/', UpdateBlogPostView.as_view(), name='update-post'),
    path('posts/<slug:slug>/delete/', DeleteBlogPostView.as_view(), name='delete-post'),
    
    # Comments
    path('comments/create/', CreateCommentView.as_view(), name='create-comment'),
    path('posts/<slug:slug>/comments/', PostCommentsView.as_view(), name='post-comments'),
    path('comments/<int:pk>/update/', UpdateCommentView.as_view(), name='update-comment'),
    path('comments/<int:pk>/delete/', DeleteCommentView.as_view(), name='delete-comment'),
    
    # Stats
    path('stats/', blog_stats, name='blog-stats'),
]