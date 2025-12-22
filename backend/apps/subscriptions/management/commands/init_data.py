from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.subscriptions.models import SubscriptionPlan
from apps.blog.models import BlogCategory
from apps.users.models import User

class Command(BaseCommand):
    help = 'Initialize database with default data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating initial data...')
        
        # Create subscription plans
        plans_data = [
            {
                'name': 'Basic',
                'slug': 'basic',
                'description': 'Perfect for beginners getting started with crypto trading signals',
                'price': 50.00,
                'duration_days': 30,
                'features': [
                    '3-5 signals daily',
                    'Basic market analysis',
                    'Telegram group access',
                    'Email support'
                ],
                'signals_per_day': 5,
                'is_popular': False,
                'display_order': 1
            },
            {
                'name': 'Premium',
                'slug': 'premium',
                'description': 'Most popular plan for serious traders',
                'price': 150.00,
                'duration_days': 90,
                'features': [
                    '5-10 signals daily',
                    'Advanced technical analysis',
                    'VIP Telegram group',
                    'Priority support',
                    'Weekly market reports',
                    'Risk management guides'
                ],
                'signals_per_day': 10,
                'is_popular': True,
                'display_order': 2
            },
            {
                'name': 'Elite',
                'slug': 'elite',
                'description': 'For professional traders seeking maximum profit',
                'price': 400.00,
                'duration_days': 365,
                'features': [
                    'Unlimited signals',
                    '1-on-1 mentorship sessions',
                    'Exclusive elite group',
                    '24/7 priority support',
                    'Custom trading strategies',
                    'Monthly video calls',
                    'Early access to new features'
                ],
                'signals_per_day': 999,
                'is_popular': False,
                'display_order': 3
            }
        ]
        
        for plan_data in plans_data:
            plan, created = SubscriptionPlan.objects.get_or_create(
                slug=plan_data['slug'],
                defaults=plan_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created plan: {plan.name}'))
            else:
                self.stdout.write(f'Plan already exists: {plan.name}')
        
        # Create blog categories
        categories_data = [
            {'name': 'Trading Strategies', 'slug': 'trading-strategies', 'icon': 'TrendingUp'},
            {'name': 'Market Analysis', 'slug': 'market-analysis', 'icon': 'BarChart3'},
            {'name': 'Crypto News', 'slug': 'crypto-news', 'icon': 'Newspaper'},
            {'name': 'Education', 'slug': 'education', 'icon': 'GraduationCap'},
            {'name': 'Success Stories', 'slug': 'success-stories', 'icon': 'Trophy'},
            {'name': 'Risk Management', 'slug': 'risk-management', 'icon': 'Shield'},
        ]
        
        for cat_data in categories_data:
            category, created = BlogCategory.objects.get_or_create(
                slug=cat_data['slug'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {category.name}'))
            else:
                self.stdout.write(f'Category already exists: {category.name}')
        
        # Create admin user if not exists
        email = 'admin@dyjsignals.com'
        if not User.objects.filter(email=email).exists():
            User.objects.create_superuser(
                email=email,
                password='Active@@2025..@@',  # Change this!
                first_name='Admin',
                last_name='User'
            )
            self.stdout.write(self.style.SUCCESS(f'Created admin user: {email}'))
        else:
            self.stdout.write(f'Admin user already exists: {email}')
        
        self.stdout.write(self.style.SUCCESS('Initial data created successfully!'))