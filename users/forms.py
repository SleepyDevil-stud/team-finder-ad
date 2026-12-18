import re
from urllib.parse import urlparse

from django import forms
from django.core.exceptions import ValidationError

from .models import User


def normalize_phone(value):
    digits = re.sub(r'\D', '', value or '')
    if len(digits) == 11 and digits.startswith('8'):
        return '+7' + digits[1:]
    if len(digits) == 11 and digits.startswith('7'):
        return '+' + digits
    return value


def validate_phone(value):
    if not re.fullmatch(
        r'(?:8\d{10}|\+7\d{10})', value or ''
    ):
        raise ValidationError(
            'Введите телефон в формате '
            '8XXXXXXXXXX или +7XXXXXXXXXX.'
        )
    normalized = normalize_phone(value)
    qs = User.objects.filter(
        phone__in=[normalized, '8' + normalized[2:]]
    )
    if qs.exists():
        raise ValidationError(
            'Пользователь с таким номером телефона '
            'уже зарегистрирован.'
        )
    return value


def validate_github(value):
    if value:
        parsed = urlparse(value)
        if (
            parsed.scheme not in ('http', 'https')
            or parsed.netloc.lower() not in (
                'github.com',
                'www.github.com',
            )
        ):
            raise ValidationError(
                'Укажите корректную ссылку на github.com.'
            )
    return value


class RegisterForm(forms.Form):
    name = forms.CharField(
        max_length=124,
        label='Имя',
        widget=forms.TextInput(attrs={'placeholder': 'Имя'}),
    )
    surname = forms.CharField(
        max_length=124,
        label='Фамилия',
        widget=forms.TextInput(attrs={'placeholder': 'Фамилия'}),
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'placeholder': 'Email'}),
    )
    phone = forms.CharField(
        max_length=12,
        label='Телефон',
        widget=forms.TextInput(
            attrs={
                'placeholder': '8XXXXXXXXXX или +7XXXXXXXXXX',
            }
        ),
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Пароль'}),
    )

    def clean_email(self):
        email = User.objects.normalize_email(
            self.cleaned_data['email']
        )
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError(
                'Пользователь с таким email уже существует.'
            )
        return email

    def clean_phone(self):
        return validate_phone(self.cleaned_data['phone'])


class LoginForm(forms.Form):
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'placeholder': 'Email'}),
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Пароль'}),
    )


class ProfileForm(forms.ModelForm):
    phone = forms.CharField(max_length=12, label='Телефон')

    class Meta:
        model = User
        fields = (
            'name',
            'surname',
            'avatar',
            'about',
            'phone',
            'github_url',
        )
        widgets = {'about': forms.Textarea(attrs={'rows': 4})}

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

    def clean_phone(self):
        value = self.cleaned_data['phone']
        if not re.fullmatch(
            r'(?:8\d{10}|\+7\d{10})', value
        ):
            raise ValidationError(
                'Введите телефон в формате '
                '8XXXXXXXXXX или +7XXXXXXXXXX.'
            )
        normalized = normalize_phone(value)
        qs = User.objects.exclude(
            pk=self.user.pk if self.user else None
        )
        for user in qs:
            if normalize_phone(user.phone) == normalized:
                raise ValidationError(
                    'Пользователь с таким номером телефона '
                    'уже зарегистрирован.'
                )
        return value

    def clean_github_url(self):
        return validate_github(
            self.cleaned_data.get('github_url', '')
        )