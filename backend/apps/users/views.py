# backend/apps/users/views.py

from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login
from django.db.models import Sum, Count
from .models import User, UserProfile
from .serializers import (
    UserSerializer,
    RegisterSerializer,
    LoginSerializer,
    ChangePasswordSerializer,
    UpdateProfileSerializer,
    UserProfileSerializer,
    UserStatsSerializer
)

class RegisterView(generics.CreateAPIView):
    """User registration endpoint"""
    
    queryset = User.objects.all()
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': 'Registration successful!'
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """User login endpoint"""
    
    permission_classes = [permissions.AllowAny]
    serializer_class = LoginSerializer
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        login(request, user)
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': 'Login successful!'
        })


class LogoutView(APIView):
    """User logout endpoint"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            return Response({
                'message': 'Logout successful!'
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'error': 'Invalid token'
            }, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """Get and update user profile"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserSerializer
    
    def get_object(self):
        return self.request.user


class UpdateUserView(generics.UpdateAPIView):
    """Update user information"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UpdateProfileSerializer
    
    def get_object(self):
        return self.request.user


class UpdateUserProfileView(generics.UpdateAPIView):
    """Update extended user profile"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserProfileSerializer
    
    def get_object(self):
        return self.request.user.profile


class ChangePasswordView(APIView):
    """Change user password"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return Response({
            'message': 'Password changed successfully!'
        })


class UserStatsView(APIView):
    """Get user statistics"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        # Calculate total paid
        from apps.subscriptions.models import Payment
        total_paid = Payment.objects.filter(
            user=user,
            status='confirmed'
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # Get subscription history
        from apps.subscriptions.models import Subscription
        subscriptions = Subscription.objects.filter(user=user)
        subscription_history = [{
            'plan': sub.plan.name,
            'start_date': sub.start_date,
            'end_date': sub.end_date,
            'status': sub.status
        } for sub in subscriptions]
        
        # Get referral count
        total_referrals = User.objects.filter(referred_by=user).count()
        
        # Trading stats from profile
        profile = user.profile
        trading_stats = {
            'total_trades': profile.total_trades,
            'profitable_trades': profile.profitable_trades,
            'total_profit': float(profile.total_profit),
            'win_rate': profile.win_rate
        }
        
        data = {
            'total_paid': float(total_paid),
            'active_subscription': user.subscription_status,
            'days_remaining': user.days_remaining,
            'total_referrals': total_referrals,
            'trading_stats': trading_stats,
            'subscription_history': subscription_history
        }
        
        serializer = UserStatsSerializer(data)
        return Response(serializer.data)


class ReferralInfoView(APIView):
    """Get user's referral information"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        referrals = User.objects.filter(referred_by=user)
        
        return Response({
            'referral_code': user.referral_code,
            'total_referrals': referrals.count(),
            'referrals': [{
                'email': ref.email,
                'name': ref.full_name,
                'joined_date': ref.created_at,
                'is_subscribed': ref.is_subscribed
            } for ref in referrals]
        })


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def validate_referral_code(request):
    """Validate a referral code"""
    
    code = request.data.get('code')
    if not code:
        return Response({
            'valid': False,
            'message': 'Referral code is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(referral_code=code)
        return Response({
            'valid': True,
            'message': 'Valid referral code',
            'referrer_name': user.full_name or user.email.split('@')[0]
        })
    except User.DoesNotExist:
        return Response({
            'valid': False,
            'message': 'Invalid referral code'
        }, status=status.HTTP_404_NOT_FOUND)