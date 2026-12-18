from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = "Генерирует аватарки для пользователей, у которых их нет"

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Перегенерировать аватарки даже у пользователей, у которых они уже есть",
        )

    def handle(self, *args, **options):
        User = get_user_model()
        force = options["force"]
        updated = 0

        for user in User.objects.all():
            if force or not user.avatar:
                # save() сам вызовет generate_avatar, если avatar пустой;
                # при --force предварительно очищаем поле
                if force:
                    user.avatar = ""
                user.save()
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(f"Сгенерировано аватарок: {updated}")
        )