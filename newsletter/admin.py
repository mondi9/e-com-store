from django.contrib import admin
from .models import Subscriber
from django.core.mail import send_mass_mail
from django.conf import settings
# Register your models here.


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at')
    actions = ['send_newsletter_action']

    def send_newsletter_action(self, request, queryset):
        subject = "🌟 New Deals from E-trade-bata"
        message = (
            "Hey there!\n\nOur store just added new deals you’ll love. "
            "Visit E-trade-bata Store now to check them out!"
        )

        recipient_list = [email_subscribers.email for email_subscribers in queryset]
        messages = [
            (subject, message, settings.DEFAULT_FROM_EMAIL, [email])
            for email in recipient_list
        ]
        send_mass_mail(messages, fail_silently=False)

        self.message_user(request, f"Newsletter sent to {len(recipient_list)} selected subscribers.")

    send_newsletter_action.short_description = "Send newsletter to selected subscribers"
