from django import forms
from .models import User


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'avatar', 'bio']
        labels = {
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'phone': 'Телефон',
            'avatar': 'Аватар',
            'bio': 'О себе',
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone == '':
            return phone
        if not phone.startswith('+992') or len(phone) != 13:
            raise forms.ValidationError('Телефон в формате +992XXXXXXXXX')
        return phone
