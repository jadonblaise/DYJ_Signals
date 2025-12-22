# backend/apps/subscriptions/views.py

from rest_framework import status, generics, permissions, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.conf import settings
from django.db.models import Sum, Count, Q
from django.utils import timezone
from .models import SubscriptionPlan, Payment, Subscription
from .serializers import (
    SubscriptionPlanSerializer,
    PaymentSerializer,
    CreatePaymentSerializer,
    SubscriptionSerializer,
    PaymentVerificationSerializer
)

class SubscriptionPlanViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for subscription plans"""
    
    queryset = SubscriptionPlan.objects.filter(is_active=True)
    serializer_class = SubscriptionPlanSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'
    
    def get_queryset(self):
        return self.queryset.order_by('display_order', 'price')


class CreatePaymentView(generics.CreateAPIView):
    """Create new payment"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CreatePaymentSerializer
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['payment_wallet_address'] = settings.PAYMENT_WALLET_ADDRESS
        return context
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payment = serializer.save()
        
        # Trigger async verification task
        from .tasks import verify_payment_task
        verify_payment_task.delay(str(payment.id))
        
        return Response({
            'payment': PaymentSerializer(payment).data,
            'message': 'Payment submitted successfully. Verification in progress...'
        }, status=status.HTTP_201_CREATED)


class PaymentListView(generics.ListAPIView):
    """List user's payments"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PaymentSerializer
    
    def get_queryset(self):
        return Payment.objects.filter(
            user=self.request.user
        ).order_by('-created_at')


class PaymentDetailView(generics.RetrieveAPIView):
    """Get payment details"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PaymentSerializer
    lookup_field = 'id'
    
    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user)


class VerifyPaymentView(APIView):
    """Manual payment verification trigger"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, payment_id):
        try:
            payment = Payment.objects.get(
                id=payment_id,
                user=request.user
            )
        except Payment.DoesNotExist:
            return Response({
                'error': 'Payment not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        if payment.status == 'confirmed':
            return Response({
                'message': 'Payment already confirmed',
                'status': 'confirmed'
            })
        
        # Trigger verification
        from .tasks import verify_payment_task
        verify_payment_task.delay(str(payment.id))
        
        return Response({
            'message': 'Verification initiated',
            'payment_id': str(payment.id),
            'status': payment.status
        })


class PaymentStatusView(APIView):
    """Check payment status"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, payment_id):
        try:
            payment = Payment.objects.get(
                id=payment_id,
                user=request.user
            )
        except Payment.DoesNotExist:
            return Response({
                'error': 'Payment not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        verified = payment.status == 'confirmed'
        message = self._get_status_message(payment)
        
        data = {
            'payment_id': str(payment.id),
            'status': payment.status,
            'confirmations': payment.confirmations,
            'required_confirmations': payment.required_confirmations,
            'message': message,
            'verified': verified
        }
        
        serializer = PaymentVerificationSerializer(data)
        return Response(serializer.data)
    
    def _get_status_message(self, payment):
        """Get user-friendly status message"""
        if payment.status == 'confirmed':
            return 'Payment confirmed! Your subscription is now active.'
        elif payment.status == 'verifying':
            return f'Verifying payment... ({payment.confirmations}/{payment.required_confirmations} confirmations)'
        elif payment.status == 'pending':
            return 'Payment pending verification. This may take a few minutes.'
        elif payment.status == 'failed':
            return 'Payment verification failed. Please contact support.'
        elif payment.status == 'expired':
            return 'Payment verification expired. Please submit a new payment.'
        return 'Payment status unknown.'


class SubscriptionListView(generics.ListAPIView):
    """List user's subscriptions"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = SubscriptionSerializer
    
    def get_queryset(self):
        return Subscription.objects.filter(
            user=self.request.user
        ).order_by('-created_at')


class ActiveSubscriptionView(APIView):
    """Get user's active subscription"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        try:
            subscription = Subscription.objects.get(
                user=request.user,
                status='active',
                end_date__gt=timezone.now()
            )
            serializer = SubscriptionSerializer(subscription)
            return Response(serializer.data)
        except Subscription.DoesNotExist:
            return Response({
                'message': 'No active subscription',
                'subscription_status': request.user.subscription_status
            }, status=status.HTTP_404_NOT_FOUND)


class CancelSubscriptionView(APIView):
    """Cancel active subscription"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, subscription_id):
        try:
            subscription = Subscription.objects.get(
                id=subscription_id,
                user=request.user,
                status='active'
            )
        except Subscription.DoesNotExist:
            return Response({
                'error': 'Active subscription not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        subscription.cancel()
        
        return Response({
            'message': 'Subscription cancelled successfully',
            'subscription': SubscriptionSerializer(subscription).data
        })


class GetPaymentAddressView(APIView):
    """Get payment wallet address"""
    
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        return Response({
            'wallet_address': settings.PAYMENT_WALLET_ADDRESS,
            'network': 'TRC-20',
            'currency': 'USDT',
            'contract_address': settings.USDT_CONTRACT_ADDRESS
        })


@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def subscription_stats(request):
    """Get subscription statistics (admin only)"""
    
    total_subs = Subscription.objects.count()
    active_subs = Subscription.objects.filter(
        status='active',
        end_date__gt=timezone.now()
    ).count()
    expired_subs = Subscription.objects.filter(
        Q(status='expired') | Q(end_date__lte=timezone.now())
    ).count()
    
    # Revenue calculations
    total_revenue = Payment.objects.filter(
        status='confirmed'
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Monthly revenue (last 30 days)
    from datetime import timedelta
    thirty_days_ago = timezone.now() - timedelta(days=30)
    monthly_revenue = Payment.objects.filter(
        status='confirmed',
        created_at__gte=thirty_days_ago
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Plan distribution
    plan_dist = Subscription.objects.filter(
        status='active'
    ).values('plan__name').annotate(count=Count('id'))
    
    plan_distribution = {
        item['plan__name']: item['count'] for item in plan_dist
    }
    
    return Response({
        'total_subscriptions': total_subs,
        'active_subscriptions': active_subs,
        'expired_subscriptions': expired_subs,
        'total_revenue': float(total_revenue),
        'monthly_revenue': float(monthly_revenue),
        'plan_distribution': plan_distribution
    })