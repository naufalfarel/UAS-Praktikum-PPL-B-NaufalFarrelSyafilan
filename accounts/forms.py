from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True, label='Nama Depan')
    last_name = forms.CharField(max_length=50, required=False, label='Nama Belakang')
    nim_nip = forms.CharField(max_length=20, required=False, label='NIM/NIP')
    role = forms.ChoiceField(choices=[('mahasiswa', 'Mahasiswa'), ('staf', 'Staf Lab')], label='Role')

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'nim_nip', 'role', 'password1', 'password2']
