# backend/apps/subscriptions/tasks.py

from celery import shared_task
from django.conf import settings
from django.utils import timezone
from .models import Payment
import logging

logger = logging.getLogger(__name__)

@shared_task
def verify_payment_task(payment_id):
    """
    Celery task to verify payment on blockchain
    """
    try:
        payment = Payment.objects.get(id=payment_id)
    except Payment.DoesNotExist:
        logger.error(f"Payment {payment_id} not found")
        return
    
    # Skip if already confirmed
    if payment.status == 'confirmed':
        logger.info(f"Payment {payment_id} already confirmed")
        return
    
    # Update status to verifying
    payment.status = 'verifying'
    payment.verification_attempts += 1
    payment.last_verification_attempt = timezone.now()
    payment.save()
    
    try:
        # Import blockchain verification utility
        from utils.blockchain import verify_tron_transaction
        
        # Verify transaction based on network
        if payment.network == 'trc20':
            result = verify_tron_transaction(
                tx_hash=payment.transaction_hash,
                expected_to_address=settings.PAYMENT_WALLET_ADDRESS,
                expected_amount=float(payment.amount)
            )
        else:
            logger.error(f"Unsupported network: {payment.network}")
            payment.mark_as_failed(f"Unsupported network: {payment.network}")
            return
        
        if result['verified']:
            # Payment verified successfully
            payment.confirmations = result.get('confirmations', 1)
            payment.from_address = result.get('from_address', '')
            payment.mark_as_confirmed()
            
            logger.info(f"Payment {payment_id} confirmed successfully")
            
            # Send confirmation email
            send_payment_confirmation_email.delay(payment_id)
            
            # Send Telegram invite
            send_telegram_invite.delay(str(payment.user.id))
            
        else:
            # Verification failed
            error_message = result.get('error', 'Verification failed')
            logger.warning(f"Payment {payment_id} verification failed: {error_message}")
            
            # Retry if attempts < max_attempts
            if payment.verification_attempts < 5:
                # Retry after 5 minutes
                verify_payment_task.apply_async(
                    args=[payment_id],
                    countdown=300
                )
            else:
                payment.mark_as_failed(error_message)
    
    except Exception as e:
        logger.error(f"Error verifying payment {payment_id}: {str(e)}")
        payment.status = 'pending'
        payment.save()
        
        # Retry
        if payment.verification_attempts < 5:
            verify_payment_task.apply_async(
                args=[payment_id],
                countdown=300
            )


@shared_task
def send_payment_confirmation_email(payment_id):
    """Send payment confirmation email"""
    try:
        from django.core.mail import send_mail
        from django.template.loader import render_to_string
        
        payment = Payment.objects.get(id=payment_id)
        user = payment.user
        
        subject = f"Payment Confirmed - {payment.plan.name} Subscription"
        
        message = f"""
        Hi {user.full_name or user.email},
        
        Your payment has been confirmed!
        
        Subscription Details:
        - Plan: {payment.plan.name}
        - Amount: {payment.amount} {payment.currency}
        - Duration: {payment.plan.duration_days} days
        - Expires: {user.subscription_end.strftime('%Y-%m-%d')}
        
        You now have access to our {payment.plan.name} Telegram group.
        
        Thank you for subscribing!
        
        DYJSignals Team
        """
        
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        
        logger.info(f"Confirmation email sent to {user.email}")
    
    except Exception as e:
        logger.error(f"Error sending confirmation email: {str(e)}")


@shared_task
def send_telegram_invite(user_id):
    """Send Telegram group invite to user"""
    try:
        from apps.users.models import User
        from utils.telegram import send_group_invite
        
        user = User.objects.get(id=user_id)
        
        # Determine which group based on subscription
        group_link = None
        if user.subscription_status == 'basic':
            group_link = settings.TELEGRAM_GROUP_BASIC
        elif user.subscription_status == 'premium':
            group_link = settings.TELEGRAM_GROUP_PREMIUM
        elif user.subscription_status == 'elite':
            group_link = settings.TELEGRAM_GROUP_ELITE
        
        if group_link:
            send_group_invite(user, group_link)
            user.telegram_invite_sent = True
            user.save()
            
            logger.info(f"Telegram invite sent to {user.email}")
    
    except Exception as e:
        logger.error(f"Error sending Telegram invite: {str(e)}")


@shared_task
def check_expired_subscriptions():
    """
    Periodic task to check and expire subscriptions
    Run this daily via Celery Beat
    """
    from apps.subscriptions.models import Subscription
    
    expired_subs = Subscription.objects.filter(
        status='active',
        end_date__lte=timezone.now()
    )
    
    count = 0
    for sub in expired_subs:
        sub.status = 'expired'
        sub.save()
        
        # Update user status
        sub.user.deactivate_subscription()
        
        count += 1
        logger.info(f"Expired subscription {sub.id} for user {sub.user.email}")
    
    logger.info(f"Expired {count} subscriptions")
    return count
