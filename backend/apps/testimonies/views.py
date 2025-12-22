# backend/apps/testimonials/views.py

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import Testimonial
from .serializers import (
    TestimonialSerializer,
    CreateTestimonialSerializer,
    PublicTestimonialSerializer
)

class PublicTestimonialListView(generics.ListAPIView):
    """List approved testimonials (public)"""
    
    permission_classes = [permissions.AllowAny]
    serializer_class = PublicTestimonialSerializer
    
    def get_queryset(self):
        return Testimonial.objects.filter(
            status='approved'
        ).order_by('-is_featured', 'display_order', '-created_at')


class CreateTestimonialView(generics.CreateAPIView):
    """Create new testimonial (authenticated users)"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CreateTestimonialSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        testimonial = serializer.save()
        
        return Response({
            'testimonial': TestimonialSerializer(testimonial).data,
            'message': 'Thank you! Your testimonial has been submitted for review.'
        }, status=status.HTTP_201_CREATED)


class UserTestimonialListView(generics.ListAPIView):
    """List current user's testimonials"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = TestimonialSerializer
    
    def get_queryset(self):
        return Testimonial.objects.filter(
            user=self.request.user
        ).order_by('-created_at')


class UpdateTestimonialView(generics.UpdateAPIView):
    """Update user's testimonial"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CreateTestimonialSerializer
    
    def get_queryset(self):
        return Testimonial.objects.filter(
            user=self.request.user,
            status='pending'  # Only allow editing pending testimonials
        )


class DeleteTestimonialView(generics.DestroyAPIView):
    """Delete user's testimonial"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Testimonial.objects.filter(user=self.request.user)
