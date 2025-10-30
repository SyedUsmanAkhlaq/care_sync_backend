import random
from django.core.mail import send_mail
from django.conf import settings


def generate_otp():
    """Generate a random 4-digit OTP as a string"""
    return f"{random.randint(0, 9999):04d}"


def send_otp_email(email, otp):
    """
    Send OTP to user's email for password reset.
    Returns True if successful, False otherwise.
    """
    subject = 'Password Reset OTP - CareSync'
    
    message = f"""
Hi,

Your password reset OTP is: {otp}

This code will expire in 15 minutes.

If you didn't request this password reset, please ignore this email.

Thanks,
CareSync Team
"""
    
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@caresync.com')
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=[email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Failed to send OTP email to {email}: {str(e)}")
        return False