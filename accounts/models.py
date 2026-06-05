from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('mahasiswa', 'Mahasiswa'),
        ('staf', 'Staf Lab'),
        ('admin', 'Admin'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='mahasiswa')
    nim_nip = models.CharField(max_length=20, blank=True, null=True, verbose_name='NIM/NIP')
    phone = models.CharField(max_length=15, blank=True, null=True, verbose_name='No. HP')

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_admin_staff(self):
        return self.role in ['admin', 'staf']
