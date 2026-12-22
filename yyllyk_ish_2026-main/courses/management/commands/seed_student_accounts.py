from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create missing 222201-222216 accounts without resetting existing passwords"

    def handle(self, *args, **options):
        user_model = get_user_model()
        created_count = 0

        for number in range(222201, 222217):
            username = str(number)
            user, created = user_model.objects.get_or_create(username=username)
            if created:
                user.set_unusable_password()
                user.save(update_fields=["password"])
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {created_count} accounts; existing accounts and "
                "passwords were left unchanged. Set a unique password for "
                "each new account through Django admin before distributing it."
            )
        )
