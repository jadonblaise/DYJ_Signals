# backend/apps/subscriptions/serializers.py

from rest_framework import serializers
from django.utils import timezone
from .models import SubscriptionPlan, Payment, Subscription, PaymentWebhook


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    """Serializer for subscription plans"""
    
    class Meta:
        model = SubscriptionPlan
        fields = [
            'id',
            'name',
            'slug',
            'description',
            'price',
            'currency',
            'duration_days',
            'features',
            'signals_per_day',
            'telegram_group_link',
            'is_popular',
            'is_active',
            'display_order',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PaymentSerializer(serializers.ModelSerializer):
    """Serializer for payment details"""
    
    plan_name = serializers.CharField(source='plan.name', read_only=True)
    plan_slug = serializers.CharField(source='plan.slug', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    network_display = serializers.CharField(source='get_network_display', read_only=True)
    
    class Meta:
        model = Payment
        fields = [
            'id',
            'user',
            'user_email',
            'plan',
            'plan_name',
            'plan_slug',
            'amount',
            'currency',
            'network',
            'network_display',
            'transaction_hash',
            'from_address',
            'to_address',
            'status',
            'status_display',
            'confirmations',
            'required_confirmations',
            'verified_at',
            'verification_attempts',
            'last_verification_attempt',
            'admin_notes',
            'processed_by',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'id',
            'user',
            'status',
            'confirmations',
            'verified_at',
            'verification_attempts',
            'last_verification_attempt',
            'processed_by',
            'created_at',
            'updated_at'
        ]


class CreatePaymentSerializer(serializers.ModelSerializer):
    """Serializer for creating new payments"""
    
    plan_slug = serializers.SlugRelatedField(
        queryset=SubscriptionPlan.objects.filter(is_active=True),
        slug_field='slug',
        source='plan'
    )
    payment_wallet_address = serializers.CharField(read_only=True)
    
    class Meta:
        model = Payment
        fields = [
            'plan_slug',
            'amount',
            'currency',
            'network',
            'transaction_hash',
            'from_address',
            'to_address',
            'payment_wallet_address'
        ]
    
    def validate_plan_slug(self, value):
        """Validate plan exists and is active"""
        if not value or not value.is_active:
            raise serializers.ValidationError("Selected plan is not available.")
        return value
    
    def validate_transaction_hash(self, value):
        """Validate transaction hash is unique"""
        if Payment.objects.filter(transaction_hash=value).exists():
            raise serializers.ValidationError("This transaction hash has already been used.")
        return value
    
    def validate_amount(self, value):
        """Validate payment amount matches plan price"""
        # Get plan from initial_data (before SlugRelatedField conversion)
        plan_slug = self.initial_data.get('plan_slug')
        if plan_slug:
            try:
                plan_obj = SubscriptionPlan.objects.get(slug=plan_slug, is_active=True)
                if value != plan_obj.price:
                    raise serializers.ValidationError(
                        f"Payment amount must be {plan_obj.price} {plan_obj.currency}"
                    )
            except SubscriptionPlan.DoesNotExist:
                raise serializers.ValidationError("Invalid plan selected.")
        return value
    
    def validate(self, attrs):
        """Validate payment details"""
        # Get payment wallet address from context
        payment_wallet_address = self.context.get('payment_wallet_address', '')
        
        # Validate to_address matches payment wallet
        to_address = attrs.get('to_address', '').strip()
        if to_address and payment_wallet_address:
            if to_address.lower() != payment_wallet_address.lower():
                raise serializers.ValidationError({
                    'to_address': 'Payment address does not match our wallet address.'
                })
        
        return attrs
    
    def create(self, validated_data):
        """Create payment with current user"""
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class PaymentVerificationSerializer(serializers.Serializer):
    """Serializer for payment verification status"""
    
    payment_id = serializers.UUIDField()
    status = serializers.CharField()
    confirmations = serializers.IntegerField()
    required_confirmations = serializers.IntegerField()
    message = serializers.CharField()
    verified = serializers.BooleanField()


class SubscriptionSerializer(serializers.ModelSerializer):
    """Serializer for subscription details"""
    
    plan_name = serializers.CharField(source='plan.name', read_only=True)
    plan_slug = serializers.CharField(source='plan.slug', read_only=True)
    plan_price = serializers.DecimalField(source='plan.price', max_digits=10, decimal_places=2, read_only=True)
    plan_features = serializers.ListField(source='plan.features', read_only=True)
    plan_signals_per_day = serializers.IntegerField(source='plan.signals_per_day', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_active = serializers.ReadOnlyField()
    days_remaining = serializers.ReadOnlyField()
    payment_id = serializers.UUIDField(source='payment.id', read_only=True)
    payment_status = serializers.CharField(source='payment.status', read_only=True)
    
    class Meta:
        model = Subscription
        fields = [
            'id',
            'user',
            'user_email',
            'plan',
            'plan_name',
            'plan_slug',
            'plan_price',
            'plan_features',
            'plan_signals_per_day',
            'payment',
            'payment_id',
            'payment_status',
            'start_date',
            'end_date',
            'cancelled_at',
            'status',
            'status_display',
            'is_active',
            'days_remaining',
            'auto_renewal',
            'telegram_invite_sent',
            'telegram_joined_at',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'id',
            'user',
            'payment',
            'telegram_invite_sent',
            'telegram_joined_at',
            'created_at',
            'updated_at'
        ]


class PaymentWebhookSerializer(serializers.ModelSerializer):
    """Serializer for payment webhooks (admin/debugging)"""
    
    payment_id = serializers.UUIDField(source='payment.id', read_only=True)
    
    class Meta:
        model = PaymentWebhook
        fields = [
            'id',
            'payment',
            'payment_id',
            'source',
            'event_type',
            'payload',
            'processed',
            'processed_at',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

