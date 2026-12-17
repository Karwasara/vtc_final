from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser


class CaptchaInput(forms.TextInput):
    """Text input that always renders blank so stale CAPTCHA text is never reused."""

    def get_context(self, name, value, attrs):
        return super().get_context(name, '', attrs)


class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter username'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter password'
    }))
    captcha = forms.CharField(
        max_length=10,
        error_messages={'required': 'Please enter the CAPTCHA code.'},
        widget=CaptchaInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter CAPTCHA code',
            'autocomplete': 'off',
            'spellcheck': 'false',
        })
    )

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = [
            'username', 'email', 'phone', 'address', 'user_type', 'areas',
            'password1', 'password2'
        ]

        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'user_type': forms.Select(attrs={'class': 'form-select'}),
            'areas': forms.Select(attrs={'class': 'form-select'}),
        }

