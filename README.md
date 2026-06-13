# IBorrow — Sistem Peminjaman Lab Informatika

Aplikasi web untuk manajemen peminjaman alat laboratorium menggunakan Django.

## Teknologi
- **Backend**: Python 3.10+ / Django 5.0
- **Database**: SQLite
- **Frontend**: Django Templates + CSS murni
- **Arsitektur**: MVT (Model-View-Template)

## Fitur
- Landing page publik
- Login & Register user
- Dashboard user (peminjaman aktif, notifikasi)
- Daftar & cari alat lab
- Form pengajuan peminjaman
- Perpanjangan peminjaman
- Notifikasi status peminjaman
- Admin panel (CRUD alat, kelola peminjaman & pengguna)

## Cara Install

### 1. Prasyarat
- Python 3.10 atau lebih baru
- pip

### 2. Clone / Extract project
```bash
cd iborrow_django
```

### 3. Buat virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Migrasi database
```bash
python manage.py migrate
```

### 6. Seed data awal
```bash
python manage.py seed
```

### 7. Jalankan server
```bash
python manage.py runserver
```

Buka: http://127.0.0.1:8000

## Akun Default

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Staf Lab | staf | staf123 |
| Mahasiswa | mahasiswa | mhs123 |

## Struktur Folder

```
iborrow_django/
├── iborrow/          # Konfigurasi project
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/         # App user & autentikasi
│   ├── models.py     # Custom User model
│   ├── views.py
│   └── urls.py
├── borrowing/        # App peminjaman utama
│   ├── models.py     # Item, Borrow, Notification
│   ├── views.py
│   ├── urls.py
│   └── management/commands/seed.py
├── templates/        # HTML templates
│   └── iborrow/
│       ├── base.html
│       ├── landing.html
│       ├── dashboard.html
│       ├── items.html
│       └── admin/
├── static/css/       # CSS stylesheet
└── manage.py
```
