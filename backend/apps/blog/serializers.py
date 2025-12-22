# backend/apps/blog/serializers.py

from rest_framework import serializers
from .models import BlogCategory, BlogPost, BlogComment

class BlogCategorySerializer(serializers.ModelSerializer):
    """Serializer for blog categories"""
    
    post_count = serializers.SerializerMethodField()
    
    class Meta:
        model = BlogCategory
        fields = ['id', 'name', 'slug', 'description', 'icon', 'post_count']
    
    def get_post_count(self, obj):
        """Get number of published posts in category"""
        return obj.posts.filter(status='published').count()


class BlogCommentSerializer(serializers.ModelSerializer):
    """Serializer for blog comments"""
    
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    user_avatar = serializers.CharField(source='user.profile.avatar', read_only=True)
    replies = serializers.SerializerMethodField()
    
    class Meta:
        model = BlogComment
        fields = [
            'id',
            'user',
            'user_name',
            'user_avatar',
            'content',
            'parent',
            'replies',
            'is_approved',
            'created_at'
        ]
        read_only_fields = ['id', 'user', 'is_approved', 'created_at']
    
    def get_replies(self, obj):
        """Get nested replies"""
        if obj.replies.exists():
            return BlogCommentSerializer(
                obj.replies.filter(is_approved=True),
                many=True,
                context=self.context
            ).data
        return []


class CreateCommentSerializer(serializers.ModelSerializer):
    """Serializer for creating comments"""
    
    class Meta:
        model = BlogComment
        fields = ['post', 'content', 'parent']
    
    def create(self, validated_data):
        """Create comment with current user"""
        user = self.context['request'].user
        validated_data['user'] = user
        return super().create(validated_data)


class BlogPostListSerializer(serializers.ModelSerializer):
    """Serializer for blog post list"""
    
    category_name = serializers.CharField(source='category.name', read_only=True)
    author_name = serializers.CharField(source='author.full_name', read_only=True)
    reading_time = serializers.ReadOnlyField()
    comment_count = serializers.SerializerMethodField()
    
    class Meta:
        model = BlogPost
        fields = [
            'id',
            'title',
            'slug',
            'excerpt',
            'category',
            'category_name',
            'tags',
            'featured_image',
            'author',
            'author_name',
            'view_count',
            'reading_time',
            'comment_count',
            'is_featured',
            'published_at',
            'created_at'
        ]
    
    def get_comment_count(self, obj):
        """Get approved comment count"""
        return obj.comments.filter(is_approved=True).count()


class BlogPostDetailSerializer(serializers.ModelSerializer):
    """Serializer for blog post detail"""
    
    category = BlogCategorySerializer(read_only=True)
    author_name = serializers.CharField(source='author.full_name', read_only=True)
    reading_time = serializers.ReadOnlyField()
    comments = serializers.SerializerMethodField()
    related_posts = serializers.SerializerMethodField()
    
    class Meta:
        model = BlogPost
        fields = [
            'id',
            'title',
            'slug',
            'excerpt',
            'content',
            'category',
            'tags',
            'featured_image',
            'featured_image_alt',
            'meta_title',
            'meta_description',
            'keywords',
            'author',
            'author_name',
            'view_count',
            'reading_time',
            'comments',
            'related_posts',
            'is_featured',
            'published_at',
            'created_at',
            'updated_at'
        ]
    
    def get_comments(self, obj):
        """Get top-level comments"""
        top_level_comments = obj.comments.filter(
            parent__isnull=True,
            is_approved=True
        )
        return BlogCommentSerializer(
            top_level_comments,
            many=True,
            context=self.context
        ).data
    
    def get_related_posts(self, obj):
        """Get related posts from same category"""
        related = BlogPost.objects.filter(
            category=obj.category,
            status='published'
        ).exclude(id=obj.id)[:3]
        
        return BlogPostListSerializer(related, many=True).data


class CreateBlogPostSerializer(serializers.ModelSerializer):
    """Serializer for creating blog posts (admin only)"""
    
    class Meta:
        model = BlogPost
        fields = [
            'title',
            'slug',
            'excerpt',
            'content',
            'category',
            'tags',
            'featured_image',
            'featured_image_alt',
            'meta_title',
            'meta_description',
            'keywords',
            'status',
            'is_featured'
        ]
    
    def create(self, validated_data):
        """Create post with current user as author"""
        user = self.context['request'].user
        validated_data['author'] = user
        return super().create(validated_data)