"""Валидаторы общих для проекта значений."""

from urllib.parse import urlparse

from django.core.exceptions import ValidationError


GITHUB_HOSTS = {"github.com", "www.github.com"}


def validate_github(value):
    if not value:
        return value

    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or parsed.netloc.lower() not in GITHUB_HOSTS:
        raise ValidationError("Укажите корректную ссылку на github.com.")

    return value
