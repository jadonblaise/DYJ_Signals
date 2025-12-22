# ============================================
# backend/apps/testimonials/urls.py
# ============================================

from django.urls import path
from .views import (
    PublicTestimonialListView,
    CreateTestimonialView,
    UserTestimonialListView,
    UpdateTestimonialView,
    DeleteTestimonialView
)

app_name = 'testimonials'

urlpatterns = [
    # Public endpoints
    path('', PublicTestimonialListView.as_view(), name='testimonial-list'),
    
    # User endpoints (authenticated)
    path('create/', CreateTestimonialView.as_view(), name='create-testimonial'),
    path('my-testimonials/', UserTestimonialListView.as_view(), name='user-testimonials'),
    path('<int:pk>/update/', UpdateTestimonialView.as_view(), name='update-testimonial'),
    path('<int:pk>/delete/', DeleteTestimonialView.as_view(), name='delete-testimonial'),
]