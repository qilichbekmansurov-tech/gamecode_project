from django import forms
from .models import CustomUser

class StudentRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label='Parol')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Parolni tasdiqlang')

    class Meta:
        model = CustomUser
        fields = ['username', 'full_name', 'email']

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Parollar mos kelmadi!')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user
