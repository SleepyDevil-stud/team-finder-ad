from urllib.parse import urlparse
from django import forms
from django.core.exceptions import ValidationError
from .models import Project

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ('name', 'description', 'github_url', 'status')
        widgets = {'description': forms.Textarea(attrs={'rows': 5})}

    def clean_github_url(self):
        value = self.cleaned_data.get('github_url', '')
        if value:
            parsed = urlparse(value)
            if parsed.scheme not in ('http', 'https') or parsed.netloc.lower() not in ('github.com', 'www.github.com'):
                raise ValidationError('Укажите корректную ссылку на github.com.')
        return value
