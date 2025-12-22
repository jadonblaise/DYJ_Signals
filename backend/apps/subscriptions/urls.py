# ============================================
# backend/apps/subscriptions/urls.py
# ============================================

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SubscriptionPlanViewSet,
    CreatePaymentView,
    PaymentListView,
    PaymentDetailView,
    VerifyPaymentView,
    PaymentStatusView,
    SubscriptionListView,
    ActiveSubscriptionView,
    CancelSubscriptionView,
    GetPaymentAddressView,
    subscription_stats
)

app_name = 'subscriptions'

router = DefaultRouter()
router.register(r'plans', SubscriptionPlanViewSet, basename='plans')

urlpatterns = [
    # Router URLs
    path('', include(router.urls)),
    
    # Payment endpoints
    path('payments/create/', CreatePaymentView.as_view(), name='create-payment'),
    path('payments/', PaymentListView.as_view(), name='payment-list'),
    path('payments/<uuid:id>/', PaymentDetailView.as_view(), name='payment-detail'),
    path('payments/<uuid:payment_id>/verify/', VerifyPaymentView.as_view(), name='verify-payment'),
    path('payments/<uuid:payment_id>/status/', PaymentStatusView.as_view(), name='payment-status'),
    path('payment-address/', GetPaymentAddressView.as_view(), name='payment-address'),
    
    # Subscription endpoints
    path('my-subscriptions/', SubscriptionListView.as_view(), name='subscription-list'),
    path('active/', ActiveSubscriptionView.as_view(), name='active-subscription'),
    path('<uuid:subscription_id>/cancel/', CancelSubscriptionView.as_view(), name='cancel-subscription'),
    
    # Stats (admin only)
    path('stats/', subscription_stats, name='subscription-stats'),
]