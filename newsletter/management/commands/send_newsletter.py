from django.core.management.base import BaseCommand
from django.core.mail import send_mass_mail
from django.conf import settings
from newsletter.models import Subscriber

class Command(BaseCommand):
    help = "Send newsletter to all subscribers"

    def add_arguments(self, parser):
        parser.add_argument('--subject', type=str, help='Email subject')
        parser.add_argument('--message', type=str, help='Email message')

    def handle(self, *args, **options):
        subject = options.get('subject') or '🛍 Latest Deals Just for You!'
        message = options.get('message') or (
            "Hey there!\n\nCheck out our newest products and offers — only at E-Trade-Bata Store!"
        )

        subscribers = Subscriber.objects.all()

        if not subscribers.exists():
            self.stdout.write(self.style.WARNING("⚠ No subscribers found."))
            return

        # Prepare email list control
        recipient_list = [s.email for s in subscribers]

        # control send_mass_mail or loop through send_mail
        messages = [
            (subject, message, settings.DEFAULT_FROM_EMAIL, [email])
            for email in recipient_list
        ]
        send_mass_mail(messages, fail_silently=False)

        self.stdout.write(self.style.SUCCESS(f"Newsletter sent to {len(recipient_list)} subscribers."))