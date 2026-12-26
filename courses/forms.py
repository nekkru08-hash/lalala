from django import forms
from .models import Course, StudyGroup


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'description', 'program', 'image', 'price', 'months', 'is_open']
        labels = {
            'title': 'Название',
            'description': 'Описание',
            'program': 'Программа',
            'image': 'Картинка',
            'price': 'Цена в месяц',
            'months': 'Месяцев',
            'is_open': 'Набор открыт',
        }

    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title) < 5:
            raise forms.ValidationError('Название — минимум 5 символов')
        return title

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price <= 0:
            raise forms.ValidationError('Цена должна быть больше 0')
        return price

    def clean_months(self):
        months = self.cleaned_data.get('months')
        if months < 1 or months > 24:
            raise forms.ValidationError('Срок — от 1 до 24 месяцев')
        return months


class GroupForm(forms.ModelForm):
    class Meta:
        model = StudyGroup
        fields = ['course', 'name', 'image', 'teacher', 'days', 'time', 'room', 'start_date', 'end_date', 'max_students']
        labels = {
            'course': 'Курс',
            'name': 'Название группы',
            'image': 'Картинка',
            'teacher': 'Преподаватель',
            'days': 'Дни',
            'time': 'Время (18:00)',
            'room': 'Кабинет',
            'start_date': 'Начало (2026-01-15)',
            'end_date': 'Конец (2026-05-15)',
            'max_students': 'Мест',
        }

    def clean_end_date(self):
        start = self.cleaned_data.get('start_date')
        end = self.cleaned_data.get('end_date')
        if start is None:
            return end
        if end <= start:
            raise forms.ValidationError('Конец должен быть позже начала')
        return end

    def clean_max_students(self):
        value = self.cleaned_data.get('max_students')
        if value < 1:
            raise forms.ValidationError('Мест должно быть хотя бы 1')
        return value
