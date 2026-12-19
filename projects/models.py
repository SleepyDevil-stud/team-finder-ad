from django.db import models
from django.utils import timezone

from common.constants import PROJECT_NAME_MAX_LENGTH, SKILL_NAME_MAX_LENGTH


class Skill(models.Model):
    name = models.CharField(
        max_length=SKILL_NAME_MAX_LENGTH,
        verbose_name="Название навыка",
    )

    class Meta:
        verbose_name = "Навык"
        verbose_name_plural = "Навыки"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Project(models.Model):
    STATUS_OPEN = "open"
    STATUS_CLOSED = "closed"
    STATUS_CHOICES = [
        (STATUS_OPEN, "Открыт"),
        (STATUS_CLOSED, "Закрыт"),
    ]
    STATUS_MAX_LENGTH = max(len(value) for value, _ in STATUS_CHOICES)

    name = models.CharField(
        max_length=PROJECT_NAME_MAX_LENGTH,
        verbose_name="Название проекта",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание проекта",
    )
    owner = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="owned_projects",
        verbose_name="Автор проекта",
    )
    created_at = models.DateTimeField(
        default=timezone.now,
        verbose_name="Дата создания",
    )
    github_url = models.URLField(
        blank=True,
        verbose_name="Ссылка на Github",
    )
    status = models.CharField(
        max_length=STATUS_MAX_LENGTH,
        choices=STATUS_CHOICES,
        verbose_name="Статус проекта",
    )
    participants = models.ManyToManyField(
        "users.User",
        blank=True,
        related_name="participated_projects",
        verbose_name="Участники проекта",
    )
    skills = models.ManyToManyField(
        Skill,
        blank=True,
        related_name="projects",
        verbose_name="Навыки, необходимые проекту",
    )

    class Meta:
        verbose_name = "Проект"
        verbose_name_plural = "Проекты"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name
