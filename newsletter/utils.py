from django.core.mail import send_mail
from django.conf import settings
from .models import Subscriber


def send_newsletters(subject, message):
    """
    Sends a newsletter email to all active subscribers.
    """
    subscribers = Subscriber.objects.filter(is_active=True)
    recipient_list = [sub.email for sub in subscribers]

    if recipient_list:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,  # safer — controlled via settings.py
            recipient_list,
            fail_silently=False,
        )
    else:
        print("⚠ No active subscribers found.")


def send_confirmation_email(email):
    """
    Sends a confirmation email to a new subscriber.
    """
    subject = "Welcome to Our Newsletter!"
    message = (
        "Hello!\n\n"
        "Thank you for subscribing to our newsletter. "
        "You’ll now receive weekly updates and special offers!\n\n"
        "— The E-Trade-Bata Team"
    )

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
)