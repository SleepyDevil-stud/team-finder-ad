from django.db import models
import io
import random
import uuid

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.files.base import ContentFile
from django.db import models
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont


class UserManager(BaseUserManager):
    """Менеджер пользователей с email в качестве идентификатора."""

    def create_user(self, email, name, surname, phone, password=None, **extra_fields):
        if not email:
            raise ValueError("Email обязателен")
        if not name:
            raise ValueError("Имя обязательно")
        if not surname:
            raise ValueError("Фамилия обязательна")
        if not phone:
            raise ValueError("Телефон обязателен")

        email = self.normalize_email(email)
        user = self.model(
            email=email,
            name=name,
            surname=surname,
            phone=phone,
            **extra_fields,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, surname, phone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Суперпользователь должен иметь is_staff=True")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Суперпользователь должен иметь is_superuser=True")

        return self.create_user(
            email=email,
            name=name,
            surname=surname,
            phone=phone,
            password=password,
            **extra_fields,
        )



def generate_avatar(first_letter: str) -> ContentFile:
    """Генерирует аватарку с первой буквой имени на однотонном фоне."""
    size = 256

    background_palette = [
        (92, 122, 138),
        (108, 138, 92),
        (138, 108, 92),
        (108, 92, 138),
        (138, 122, 92),
        (92, 138, 138),
    ]

    background_color = random.choice(background_palette)
    text_color = (245, 245, 245)

    img = Image.new("RGB", (size, size), background_color)
    draw = ImageDraw.Draw(img)

    letter = (first_letter or "?").strip()[:1].upper()

    
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    font = ImageFont.truetype(font_path, 150)

    
    draw.text(
        (size / 2, size / 2),
        letter,
        fill=text_color,
        font=font,
        anchor="mm",
    )

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    filename = f"avatar_{uuid.uuid4().hex}.png"
    return ContentFile(buffer.read(), name=filename)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(
        unique=True,
        verbose_name="Email",
    )
    name = models.CharField(
        max_length=124,
        verbose_name="Имя",
    )
    surname = models.CharField(
        max_length=124,
        verbose_name="Фамилия",
    )
    avatar = models.ImageField(
        upload_to="avatars/",
        verbose_name="Аватарка",
    )
    phone = models.CharField(
        max_length=12,
        verbose_name="Телефон",
    )
    github_url = models.URLField(
        blank=True,
        verbose_name="Ссылка на Github",
    )
    about = models.TextField(
        blank=True,
        max_length=256,
        verbose_name="О профиле",
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Активный",
    )
    is_staff = models.BooleanField(
        default=False,
        verbose_name="Администратор",
    )
    favorite_projects = models.ManyToManyField("projects.Project",
                                                blank=True, 
                                                related_name="favorited_by", 
                                                verbose_name="Избранные проекты")
    date_joined = models.DateTimeField(
        default=timezone.now,
        verbose_name="Дата регистрации",
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname", "phone"]

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return f"{self.name} {self.surname} <{self.email}>"

    def save(self, *args, **kwargs):
        # Генерируем аватарку, если её ещё нет
        if not self.avatar:
            self.avatar = generate_avatar(self.name[:1] if self.name else "?")
        super().save(*args, **kwargs)