# backend/apps/users/serializers.py

from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, UserProfile

class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile"""
    
    win_rate = serializers.ReadOnlyField()
    
    class Meta:
        model = UserProfile
        fields = [
            'trading_experience',
            'preferred_exchanges',
            'trading_pairs',
            'notification_preferences',
            'total_trades',
            'profitable_trades',
            'total_profit',
            'win_rate',
            'avatar',
            'bio',
            'timezone'
        ]
        read_only_fields = ['total_trades', 'profitable_trades', 'total_profit']


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user data"""
    
    profile = UserProfileSerializer(read_only=True)
    full_name = serializers.ReadOnlyField()
    is_subscribed = serializers.ReadOnlyField()
    days_remaining = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = [
            'id',
            'email',
            'first_name',
            'last_name',
            'full_name',
            'phone_number',
            'country',
            'subscription_status',
            'subscription_start',
            'subscription_end',
            'is_subscribed',
            'days_remaining',
            'telegram_username',
            'referral_code',
            'profile',
            'created_at'
        ]
        read_only_fields = [
            'id',
            'subscription_status',
            'subscription_start',
            'subscription_end',
            'referral_code',
            'created_at'
        ]


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password2 = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )
    referral_code_used = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True
    )
    
    class Meta:
        model = User
        fields = [
            'email',
            'password',
            'password2',
            'first_name',
            'last_name',
            'phone_number',
            'country',
            'telegram_username',
            'referral_code_used'
        ]
    
    def validate(self, attrs):
        """Validate password match and referral code"""
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({
                "password": "Password fields didn't match."
            })
        
        # Validate referral code if provided
        referral_code = attrs.pop('referral_code_used', None)
        if referral_code:
            try:
                referrer = User.objects.get(referral_code=referral_code)
                attrs['referred_by'] = referrer
            except User.DoesNotExist:
                raise serializers.ValidationError({
                    "referral_code": "Invalid referral code."
                })
        
        return attrs
    
    def create(self, validated_data):
        """Create new user"""
        validated_data.pop('password2')
        password = validated_data.pop('password')
        
        user = User.objects.create_user(
            password=password,
            **validated_data
        )
        
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, attrs):
        """Validate credentials"""
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            user = authenticate(
                request=self.context.get('request'),
                username=email,
                password=password
            )
            
            if not user:
                raise serializers.ValidationError(
                    'Unable to log in with provided credentials.',
                    code='authorization'
                )
            
            if not user.is_active:
                raise serializers.ValidationError(
                    'User account is disabled.',
                    code='authorization'
                )
        else:
            raise serializers.ValidationError(
                'Must include "email" and "password".',
                code='authorization'
            )
        
        attrs['user'] = user
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change"""
    
    old_password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    new_password2 = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, attrs):
        """Validate passwords"""
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({
                "new_password": "New password fields didn't match."
            })
        return attrs
    
    def validate_old_password(self, value):
        """Validate old password"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value


class UpdateProfileSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile"""
    
    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'phone_number',
            'country',
            'telegram_username'
        ]


class UserStatsSerializer(serializers.Serializer):
    """Serializer for user statistics"""
    
    total_paid = serializers.DecimalField(max_digits=10, decimal_places=2)
    active_subscription = serializers.CharField()
    days_remaining = serializers.IntegerField()
    total_referrals = serializers.IntegerField()
    trading_stats = serializers.DictField()
    subscription_history = serializers.ListField()