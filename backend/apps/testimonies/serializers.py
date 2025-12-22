# backend/apps/testimonies/serializers.py

from rest_framework import serializers
from .models import Testimonial

class TestimonialSerializer(serializers.ModelSerializer):
    """Serializer for testimonials"""
    
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = Testimonial
        fields = [
            'id',
            'user',
            'user_name',
            'user_email',
            'title',
            'content',
            'rating',
            'profit_amount',
            'time_period',
            'screenshot',
            'is_verified',
            'status',
            'is_featured',
            'created_at'
        ]
        read_only_fields = [
            'id',
            'user',
            'status',
            'is_verified',
            'is_featured',
            'created_at'
        ]
    
    def create(self, validated_data):
        """Create testimonial with current user"""
        user = self.context['request'].user
        validated_data['user'] = user
        return super().create(validated_data)


class CreateTestimonialSerializer(serializers.ModelSerializer):
    """Serializer for creating testimonial"""
    
    class Meta:
        model = Testimonial
        fields = [
            'title',
            'content',
            'rating',
            'profit_amount',
            'time_period',
            'screenshot'
        ]
    
    def validate_rating(self, value):
        """Validate rating is between 1-5"""
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value
    
    def create(self, validated_data):
        """Create testimonial with current user"""
        user = self.context['request'].user
        
        # Check if user has active subscription
        if not user.is_subscribed:
            raise serializers.ValidationError(
                "Only active subscribers can submit testimonials."
            )
        
        validated_data['user'] = user
        return super().create(validated_data)


class PublicTestimonialSerializer(serializers.ModelSerializer):
    """Serializer for public testimonial display"""
    
    user_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Testimonial
        fields = [
            'id',
            'user_name',
            'content',
            'rating',
            'profit_amount',
            'time_period',
            'is_verified',
            'created_at'
        ]
    
    def get_user_name(self, obj):
        """Return anonymized user name"""
        name = obj.user.full_name or obj.user.email.split('@')[0]
        # Return first name + last initial (e.g., "John D.")
        parts = name.split()
        if len(parts) > 1:
            return f"{parts[0]} {parts[1][0]}."
        return f"{parts[0]}"