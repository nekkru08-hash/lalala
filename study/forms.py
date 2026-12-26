from datetime import date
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


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ['title', 'text', 'deadline', 'max_score']
        labels = {
            'title': 'Название',
            'text': 'Что сделать',
            'deadline': 'Срок сдачи (2026-01-20)',
            'max_score': 'Максимальный балл',
        }

    def clean_deadline(self):
        deadline = self.cleaned_data.get('deadline')
        if deadline < date.today():
            raise forms.ValidationError('Срок не может быть в прошлом')
        return deadline

    def clean_max_score(self):
        max_score = self.cleaned_data.get('max_score')
        if max_score < 1 or max_score > 100:
            raise forms.ValidationError('Балл — от 1 до 100')
        return max_score


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['text', 'file']
        labels = {
            'text': 'Ответ текстом',
            'file': 'Или файл',
        }

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get('text') and not cleaned_data.get('file'):
            raise forms.ValidationError('Напишите ответ или прикрепите файл')
        return cleaned_data
