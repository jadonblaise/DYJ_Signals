# ============================================
# backend/apps/users/urls.py
# ============================================

from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    LogoutView,
    UserProfileView,
    UpdateUserView,
    UpdateUserProfileView,
    ChangePasswordView,
    UserStatsView,
    ReferralInfoView,
    validate_referral_code
)

app_name = 'users'

urlpatterns = [
    # Authentication
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    
    # User profile
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('profile/update/', UpdateUserView.as_view(), name='update-profile'),
    path('profile/extended/', UpdateUserProfileView.as_view(), name='update-extended-profile'),
    path('profile/change-password/', ChangePasswordView.as_view(), name='change-password'),
    
    # User stats and referrals
    path('stats/', UserStatsView.as_view(), name='user-stats'),
    path('referrals/', ReferralInfoView.as_view(), name='referrals'),
    path('validate-referral/', validate_referral_code, name='validate-referral'),
]