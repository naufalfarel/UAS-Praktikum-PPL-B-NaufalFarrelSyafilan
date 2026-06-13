from django.db import models
from django.utils import timezone
from accounts.models import User
import uuid


class Item(models.Model):
    CONDITION_CHOICES = [
        ('baik', 'Baik'),
        ('rusak_ringan', 'Rusak Ringan'),
        ('rusak_berat', 'Rusak Berat'),
    ]
    CATEGORY_CHOICES = [
        ('elektronik', 'Elektronik'),
        ('optik', 'Optik'),
        ('mekanik', 'Mekanik'),
        ('komputer', 'Komputer'),
        ('jaringan', 'Jaringan'),
        ('lainnya', 'Lainnya'),
    ]

    code = models.CharField(max_length=20, unique=True, verbose_name='Kode Alat')
    name = models.CharField(max_length=100, verbose_name='Nama Alat')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='lainnya', verbose_name='Kategori')
    description = models.TextField(blank=True, verbose_name='Deskripsi')
    stock_total = models.PositiveIntegerField(default=1, verbose_name='Stok Total')
    stock_available = models.PositiveIntegerField(default=1, verbose_name='Stok Tersedia')
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='baik', verbose_name='Kondisi')
    location = models.CharField(max_length=100, blank=True, verbose_name='Lokasi')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Alat'
        verbose_name_plural = 'Alat'
        ordering = ['name']

    def __str__(self):
        return f"{self.code} - {self.name}"

    @property
    def is_available(self):
        return self.stock_available > 0


class Borrow(models.Model):
    STATUS_CHOICES = [
        ('menunggu', 'Menunggu Persetujuan'),
        ('disetujui', 'Disetujui'),
        ('dipinjam', 'Sedang Dipinjam'),
        ('dikembalikan', 'Dikembalikan'),
        ('ditolak', 'Ditolak'),
        ('terlambat', 'Terlambat'),
    ]

    borrow_code = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrows', verbose_name='Peminjam')
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='borrows', verbose_name='Alat')
    quantity = models.PositiveIntegerField(default=1, verbose_name='Jumlah')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='menunggu', verbose_name='Status')
    borrow_date = models.DateField(verbose_name='Tanggal Pinjam')
    return_date = models.DateField(verbose_name='Tanggal Kembali')
    actual_return_date = models.DateField(null=True, blank=True, verbose_name='Tanggal Kembali Aktual')
    purpose = models.TextField(verbose_name='Keperluan')
    notes = models.TextField(blank=True, verbose_name='Catatan')
    admin_message = models.TextField(blank=True, verbose_name='Pesan Admin')
    approved_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='approved_borrows', verbose_name='Disetujui Oleh'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Peminjaman'
        verbose_name_plural = 'Peminjaman'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.borrow_code} - {self.user.username}"

    def save(self, *args, **kwargs):
        if not self.borrow_code:
            self.borrow_code = f"BRW-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        if self.status == 'dipinjam' and self.return_date < timezone.now().date():
            return True
        return False


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=100)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    borrow = models.ForeignKey(Borrow, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.user.username}"
