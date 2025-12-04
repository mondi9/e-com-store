from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from collections import defaultdict
import csv

User = get_user_model()

class Command(BaseCommand):
    help = " Dry-run: Find and preview duplicate email addresses in the user table (auth_user)."

    def handle(self, *args, **kwargs):
        self.stdout.write(" Scanning for duplicate emails...\n")

        email_map = defaultdict(list)

        for user in User.objects.all().only('id', 'username', 'email', 'date_joined'):
            email = user.email.lower().strip() if user.email else None
            if email:
                email_map[email].append(user)

        # Filter only duplicates
        duplicates = {email: users for email, users in email_map.items() if len(users) > 1}

        if not duplicates:
            self.stdout.write(self.style.SUCCESS(" No duplicate emails found."))
            return

        with open("dry_run_duplicate_users.csv", mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['Email', 'ID', 'Username', 'Date Joined'])

            for email, users in duplicates.items():
                for user in users[1:]:  # Keep the first one, flag the rest
                    writer.writerow([email, user.id, user.username, user.date_joined])

        self.stdout.write(self.style.WARNING(
            f"\n  Dry-run complete. {sum(len(v)-1 for v in duplicates.values())} duplicates saved to 'dry_run_duplicate_users.csv'."
        ))
        self.stdout.write(self.style.NOTICE(" No users were deleted."))