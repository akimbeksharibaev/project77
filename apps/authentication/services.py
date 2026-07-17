from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

from .models import CustomUser, OTPToken, LoginAttempt


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')


def send_otp(user, request=None):
    """Generate an OTP, save it, and email it (prints to console in dev)."""
    code = OTPToken.generate_code()
    OTPToken.objects.filter(user=user, is_used=False).update(is_used=True)  # invalidate old codes
    OTPToken.objects.create(user=user, token=code)

    send_mail(
        subject='Your Lyceum Certificates login code',
        message=f'Hello {user.first_name},\n\nYour login code is: {code}\nIt expires in 5 minutes.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
    return code


def verify_otp(user, code):
    token = OTPToken.objects.filter(user=user, token=code, is_used=False).first()
    if token and token.is_valid():
        token.is_used = True
        token.save()
        return True
    return False


def is_rate_limited(email):
    """Block after 5 failed attempts in the last hour."""
    one_hour_ago = timezone.now() - timezone.timedelta(hours=1)
    recent = LoginAttempt.objects.filter(email=email, timestamp__gte=one_hour_ago, success=False)
    return recent.count() >= 5


def log_attempt(email, request, success):
    LoginAttempt.objects.create(
        email=email,
        ip_address=get_client_ip(request) if request else None,
        success=success,
    )
