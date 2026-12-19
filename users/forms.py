import re

from django import forms
from django.core.exceptions import ValidationError

from common.validators import validate_github
from .models import User


PHONE_PATTERN = re.compile(r"(?:8\d{10}|\+7\d{10})")


def normalize_phone(value):
    digits = re.sub(r"\D", "", value or "")
    if len(digits) == 11 and digits.startswith("8"):
        return "+7" + digits[1:]
    if len(digits) == 11 and digits.startswith("7"):
        return "+" + digits
    return value


def validate_phone(value, user=None):
    if not PHONE_PATTERN.fullmatch(value or ""):
        raise ValidationError(
            "Введите телефон в формате 8XXXXXXXXXX или +7XXXXXXXXXX."
        )

    normalized = normalize_phone(value)
    queryset = User.objects.all()
    if user is not None:
        queryset = queryset.exclude(pk=user.pk)

    for existing_user in queryset.only("phone"):
        if normalize_phone(existing_user.phone) == normalized:
            raise ValidationError(
                "Пользователь с таким номером телефона уже зарегистрирован."
            )
    return value


class RegisterForm(forms.ModelForm):
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={"placeholder": "Пароль"}),
    )

    class Meta:
        model = User
        fields = ("name", "surname", "email", "phone")
        labels = {
            "name": "Имя",
            "surname": "Фамилия",
            "email": "Email",
            "phone": "Телефон",
        }
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Имя"}),
            "surname": forms.TextInput(attrs={"placeholder": "Фамилия"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email"}),
            "phone": forms.TextInput(
                attrs={"placeholder": "8XXXXXXXXXX или +7XXXXXXXXXX"}
            ),
        }

    def clean_email(self):
        email = User.objects.normalize_email(self.cleaned_data["email"])
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError(
                "Пользователь с таким email уже существует."
            )
        return email

    def clean_phone(self):
        return validate_phone(self.cleaned_data["phone"])

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={"placeholder": "Email"}),
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={"placeholder": "Пароль"}),
    )


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            "name",
            "surname",
            "avatar",
            "about",
            "phone",
            "github_url",
        )
        labels = {
            "name": "Имя",
            "surname": "Фамилия",
            "phone": "Телефон",
            "github_url": "Ссылка на Github",
        }

    def clean_phone(self):
        return validate_phone(
            self.cleaned_data["phone"],
            user=self.instance,
        )

    def clean_github_url(self):
        return validate_github(self.cleaned_data.get("github_url", ""))
