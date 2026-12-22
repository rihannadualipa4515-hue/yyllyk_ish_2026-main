from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create or update the 222201-222216 student accounts"

    def handle(self, *args, **options):
        user_model = get_user_model()
        created_count = 0
        updated_count = 0

        for number in range(222201, 222217):
            username = str(number)
            user, created = user_model.objects.get_or_create(username=username)
            user.set_password("12345")
            user.is_staff = False
            user.is_superuser = False
            user.save(
                update_fields=["password", "is_staff", "is_superuser"]
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {created_count} accounts and updated "
                f"{updated_count} accounts. Password: 12345"
            )
        )
