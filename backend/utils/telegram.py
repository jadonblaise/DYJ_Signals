# ============================================
# TELEGRAM BOT UTILITY
# ============================================

# backend/utils/telegram.py

from telegram import Bot
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

def send_group_invite(user, group_link):
    """
    Send Telegram group invite link to user via email
    
    Note: For actual Telegram bot integration, you would:
    1. Have users start your bot first
    2. Store their telegram_user_id
    3. Use bot.send_message() to send the invite link
    
    For now, we'll send via email
    """
    try:
        from django.core.mail import send_mail
        
        subject = "Your Crypto Signals Telegram Group Access"
        
        message = f"""
        Hi {user.full_name or user.email},
        
        Welcome to CryptoSignalsPro {user.subscription_status.title()} Telegram Group!
        
        Click the link below to join:
        {group_link}
        
        Important:
        - This link is private and should not be shared
        - Make sure you have Telegram installed
        - Join with your registered username: @{user.telegram_username or 'your_username'}
        
        Start receiving professional trading signals now!
        
        CryptoSignalsPro Team
        """
        
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        
        logger.info(f"Telegram invite sent to {user.email}")
        return True
    
    except Exception as e:
        logger.error(f"Error sending Telegram invite: {str(e)}")
        return False


def send_telegram_notification(user_id, message):
    """
    Send notification via Telegram bot
    Requires user to have started the bot and saved telegram_user_id
    """
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.warning("Telegram bot token not configured")
        return False
    
    try:
        bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
        bot.send_message(
            chat_id=user_id,
            text=message,
            parse_mode='HTML'
        )
        return True
    except Exception as e:
        logger.error(f"Error sending Telegram notification: {str(e)}")
        return False