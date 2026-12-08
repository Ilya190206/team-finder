from django import forms
from .models import Project
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description', 'github_url', 'status']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название проекта'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Описание проекта'}),
            'github_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'Ссылка на GitHub'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'name': 'Название',
            'description': 'Описание',
            'github_url': 'Ссылка на GitHub',
            'status': 'Статус',
        }

    def clean_github_url(self):
        url = self.cleaned_data.get('github_url')
        if url:
            validator = URLValidator()
            try:
                validator(url)
            except ValidationError:
                raise forms.ValidationError("Введите корректный URL.")
            if "github.com" not in url:
                raise forms.ValidationError("Ссылка должна вести на GitHub.")
        return url