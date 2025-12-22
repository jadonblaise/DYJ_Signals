# backend/apps/blog/views.py

from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q
from .models import BlogCategory, BlogPost, BlogComment
from .serializers import (
    BlogCategorySerializer,
    BlogPostListSerializer,
    BlogPostDetailSerializer,
    CreateBlogPostSerializer,
    BlogCommentSerializer,
    CreateCommentSerializer
)

class BlogCategoryListView(generics.ListAPIView):
    """List all blog categories"""
    
    queryset = BlogCategory.objects.all()
    serializer_class = BlogCategorySerializer
    permission_classes = [permissions.AllowAny]


class BlogPostListView(generics.ListAPIView):
    """List published blog posts"""
    
    serializer_class = BlogPostListSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        queryset = BlogPost.objects.filter(status='published')
        
        # Filter by category
        category_slug = self.request.query_params.get('category', None)
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # Filter by tag
        tag = self.request.query_params.get('tag', None)
        if tag:
            queryset = queryset.filter(tags__contains=[tag])
        
        # Search
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(content__icontains=search) |
                Q(excerpt__icontains=search)
            )
        
        # Featured posts
        featured = self.request.query_params.get('featured', None)
        if featured and featured.lower() == 'true':
            queryset = queryset.filter(is_featured=True)
        
        return queryset.order_by('-is_featured', '-published_at')


class BlogPostDetailView(generics.RetrieveAPIView):
    """Get blog post detail"""
    
    queryset = BlogPost.objects.filter(status='published')
    serializer_class = BlogPostDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Increment view count
        instance.view_count += 1
        instance.save(update_fields=['view_count'])
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class CreateBlogPostView(generics.CreateAPIView):
    """Create blog post (admin only)"""
    
    permission_classes = [permissions.IsAdminUser]
    serializer_class = CreateBlogPostSerializer


class UpdateBlogPostView(generics.UpdateAPIView):
    """Update blog post (admin only)"""
    
    queryset = BlogPost.objects.all()
    permission_classes = [permissions.IsAdminUser]
    serializer_class = CreateBlogPostSerializer
    lookup_field = 'slug'


class DeleteBlogPostView(generics.DestroyAPIView):
    """Delete blog post (admin only)"""
    
    queryset = BlogPost.objects.all()
    permission_classes = [permissions.IsAdminUser]
    lookup_field = 'slug'


class CreateCommentView(generics.CreateAPIView):
    """Create blog comment"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CreateCommentSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = serializer.save()
        
        return Response({
            'comment': BlogCommentSerializer(comment).data,
            'message': 'Comment posted successfully!'
        }, status=status.HTTP_201_CREATED)


class PostCommentsView(generics.ListAPIView):
    """List comments for a blog post"""
    
    serializer_class = BlogCommentSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        post_slug = self.kwargs.get('slug')
        return BlogComment.objects.filter(
            post__slug=post_slug,
            parent__isnull=True,  # Only top-level comments
            is_approved=True
        ).order_by('-created_at')


class UpdateCommentView(generics.UpdateAPIView):
    """Update user's comment"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CreateCommentSerializer
    
    def get_queryset(self):
        return BlogComment.objects.filter(user=self.request.user)


class DeleteCommentView(generics.DestroyAPIView):
    """Delete user's comment"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return BlogComment.objects.filter(user=self.request.user)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def blog_stats(request):
    """Get blog statistics"""
    
    total_posts = BlogPost.objects.filter(status='published').count()
    total_views = BlogPost.objects.filter(
        status='published'
    ).aggregate(total=sum('view_count'))['total'] or 0
    total_categories = BlogCategory.objects.count()
    
    # Popular posts
    popular_posts = BlogPost.objects.filter(
        status='published'
    ).order_by('-view_count')[:5]
    
    # Recent posts
    recent_posts = BlogPost.objects.filter(
        status='published'
    ).order_by('-published_at')[:5]
    
    return Response({
        'total_posts': total_posts,
        'total_views': total_views,
        'total_categories': total_categories,
        'popular_posts': BlogPostListSerializer(popular_posts, many=True).data,
        'recent_posts': BlogPostListSerializer(recent_posts, many=True).data
    })