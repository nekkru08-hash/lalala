from django import forms
from .models import Lesson, Assignment, Submission


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['title', 'date', 'description', 'file', 'link']
        labels = {
            'title': 'Тема',
            'date': 'Дата (2026-01-15)',
            'description': 'Описание',
            'file': 'Файл (pdf, презентация)',
            'link': 'Ссылка (видео, статья)',
        }
