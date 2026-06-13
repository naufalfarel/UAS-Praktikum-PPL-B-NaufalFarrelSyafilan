import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth import authenticate
from .models import Item, Borrow, Notification
from accounts.models import User
import uuid
import datetime


# ─── HELPER ───────────────────────────────────────────────────────────────────

def json_error(message, status=400):
    return JsonResponse({'success': False, 'message': message}, status=status)


def item_to_dict(item):
    return {
        'id': item.id,
        'code': item.code,
        'name': item.name,
        'category': item.category,
        'description': item.description,
        'stock_total': item.stock_total,
        'stock_available': item.stock_available,
        'condition': item.condition,
        'location': item.location,
        'is_available': item.is_available,
        'created_at': item.created_at.isoformat(),
        'updated_at': item.updated_at.isoformat(),
    }


def borrow_to_dict(borrow):
    return {
        'id': borrow.id,
        'borrow_code': borrow.borrow_code,
        'user': {
            'id': borrow.user.id,
            'username': borrow.user.username,
            'full_name': borrow.user.get_full_name(),
        },
        'item': {
            'id': borrow.item.id,
            'code': borrow.item.code,
            'name': borrow.item.name,
        },
        'quantity': borrow.quantity,
        'status': borrow.status,
        'borrow_date': str(borrow.borrow_date),
        'return_date': str(borrow.return_date),
        'actual_return_date': str(borrow.actual_return_date) if borrow.actual_return_date else None,
        'purpose': borrow.purpose,
        'notes': borrow.notes,
        'admin_message': borrow.admin_message,
        'is_overdue': borrow.is_overdue,
        'created_at': borrow.created_at.isoformat(),
    }


def get_request_user(request):
    """Ambil user dari session atau Authorization header (Basic Auth)."""
    # Coba dari session Django biasa
    if request.user.is_authenticated:
        return request.user

    # Coba Basic Auth: Authorization: Basic base64(username:password)
    import base64
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    if auth_header.startswith('Basic '):
        try:
            decoded = base64.b64decode(auth_header[6:]).decode('utf-8')
            username, password = decoded.split(':', 1)
            user = authenticate(request, username=username, password=password)
            return user
        except Exception:
            pass

    return None


# ─── ITEMS API ─────────────────────────────────────────────────────────────────

@csrf_exempt
def api_items(request):
    """
    GET  /api/items/        → List semua alat
    POST /api/items/        → Tambah alat baru (admin only)
    """
    if request.method == 'GET':
        # Query params: ?search=&category=
        items = Item.objects.all()
        search = request.GET.get('search', '')
        category = request.GET.get('category', '')
        if search:
            items = items.filter(name__icontains=search)
        if category:
            items = items.filter(category=category)

        data = [item_to_dict(i) for i in items]
        return JsonResponse({
            'success': True,
            'count': len(data),
            'items': data
        })

    elif request.method == 'POST':
        user = get_request_user(request)
        if not user or not user.is_admin_staff:
            return json_error('Autentikasi diperlukan (admin/staf)', 401)

        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return json_error('Body harus berformat JSON')

        # Validasi field wajib
        required = ['code', 'name']
        for field in required:
            if not body.get(field):
                return json_error(f'Field "{field}" wajib diisi')

        if Item.objects.filter(code=body['code']).exists():
            return json_error(f'Kode alat "{body["code"]}" sudah digunakan')

        item = Item.objects.create(
            code=body['code'],
            name=body['name'],
            category=body.get('category', 'lainnya'),
            description=body.get('description', ''),
            stock_total=int(body.get('stock_total', 1)),
            stock_available=int(body.get('stock_total', 1)),
            condition=body.get('condition', 'baik'),
            location=body.get('location', ''),
        )

        return JsonResponse({
            'success': True,
            'message': 'Alat berhasil ditambahkan',
            'item': item_to_dict(item)
        }, status=201)

    return json_error('Method tidak diizinkan', 405)


@csrf_exempt
def api_item_detail(request, item_id):
    """
    GET    /api/items/<id>/   → Detail satu alat
    PUT    /api/items/<id>/   → Update alat (admin only)
    DELETE /api/items/<id>/   → Hapus alat (admin only)
    """
    try:
        item = Item.objects.get(id=item_id)
    except Item.DoesNotExist:
        return json_error('Alat tidak ditemukan', 404)

    if request.method == 'GET':
        return JsonResponse({
            'success': True,
            'item': item_to_dict(item)
        })

    elif request.method == 'PUT':
        user = get_request_user(request)
        if not user or not user.is_admin_staff:
            return json_error('Autentikasi diperlukan (admin/staf)', 401)

        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return json_error('Body harus berformat JSON')

        # Update field yang dikirim saja
        if 'code' in body:
            item.code = body['code']
        if 'name' in body:
            item.name = body['name']
        if 'category' in body:
            item.category = body['category']
        if 'description' in body:
            item.description = body['description']
        if 'stock_total' in body:
            item.stock_total = int(body['stock_total'])
        if 'stock_available' in body:
            item.stock_available = int(body['stock_available'])
        if 'condition' in body:
            item.condition = body['condition']
        if 'location' in body:
            item.location = body['location']
        item.save()

        return JsonResponse({
            'success': True,
            'message': 'Alat berhasil diperbarui',
            'item': item_to_dict(item)
        })

    elif request.method == 'DELETE':
        user = get_request_user(request)
        if not user or not user.is_admin_staff:
            return json_error('Autentikasi diperlukan (admin/staf)', 401)

        item_name = item.name
        item.delete()
        return JsonResponse({
            'success': True,
            'message': f'Alat "{item_name}" berhasil dihapus'
        })

    return json_error('Method tidak diizinkan', 405)


# ─── BORROWS API ───────────────────────────────────────────────────────────────

@csrf_exempt
def api_borrows(request):
    """
    GET  /api/borrows/    → List semua peminjaman
    POST /api/borrows/    → Buat peminjaman baru
    """
    if request.method == 'GET':
        user = get_request_user(request)
        if not user:
            return json_error('Autentikasi diperlukan', 401)

        borrows = Borrow.objects.select_related('user', 'item').all()

        # Kalau bukan admin, hanya tampilkan milik sendiri
        if not user.is_admin_staff:
            borrows = borrows.filter(user=user)

        # Filter optional
        status_filter = request.GET.get('status', '')
        if status_filter:
            borrows = borrows.filter(status=status_filter)

        data = [borrow_to_dict(b) for b in borrows]
        return JsonResponse({
            'success': True,
            'count': len(data),
            'borrows': data
        })

    elif request.method == 'POST':
        user = get_request_user(request)
        if not user:
            return json_error('Autentikasi diperlukan', 401)

        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return json_error('Body harus berformat JSON')

        required = ['item_id', 'borrow_date', 'return_date', 'purpose']
        for field in required:
            if not body.get(field):
                return json_error(f'Field "{field}" wajib diisi')

        try:
            item = Item.objects.get(id=body['item_id'])
        except Item.DoesNotExist:
            return json_error('Alat tidak ditemukan', 404)

        if not item.is_available:
            return json_error('Alat sedang tidak tersedia')

        try:
            borrow_date = datetime.date.fromisoformat(body['borrow_date'])
            return_date = datetime.date.fromisoformat(body['return_date'])
        except ValueError:
            return json_error('Format tanggal harus YYYY-MM-DD')

        if return_date <= borrow_date:
            return json_error('Tanggal kembali harus setelah tanggal pinjam')

        quantity = int(body.get('quantity', 1))
        if quantity > item.stock_available:
            return json_error(f'Stok tersedia hanya {item.stock_available}')

        borrow = Borrow.objects.create(
            user=user,
            item=item,
            quantity=quantity,
            borrow_date=borrow_date,
            return_date=return_date,
            purpose=body['purpose'],
            notes=body.get('notes', ''),
        )

        Notification.objects.create(
            user=user,
            title='Permohonan Peminjaman Dikirim',
            message=f'Permohonan peminjaman {item.name} ({borrow.borrow_code}) sedang menunggu persetujuan.',
            borrow=borrow,
        )

        return JsonResponse({
            'success': True,
            'message': 'Peminjaman berhasil dibuat',
            'borrow': borrow_to_dict(borrow)
        }, status=201)

    return json_error('Method tidak diizinkan', 405)


@csrf_exempt
def api_borrow_detail(request, borrow_id):
    """
    GET    /api/borrows/<id>/   → Detail peminjaman
    PUT    /api/borrows/<id>/   → Update status peminjaman (admin) atau perpanjang (user)
    DELETE /api/borrows/<id>/   → Hapus peminjaman
    """
    user = get_request_user(request)
    if not user:
        return json_error('Autentikasi diperlukan', 401)

    try:
        borrow = Borrow.objects.select_related('user', 'item').get(id=borrow_id)
    except Borrow.DoesNotExist:
        return json_error('Peminjaman tidak ditemukan', 404)

    # Non-admin hanya bisa akses milik sendiri
    if not user.is_admin_staff and borrow.user != user:
        return json_error('Akses ditolak', 403)

    if request.method == 'GET':
        return JsonResponse({
            'success': True,
            'borrow': borrow_to_dict(borrow)
        })

    elif request.method == 'PUT':
        try:
            body = json.loads(request.body)
        except json.JSONDecodeError:
            return json_error('Body harus berformat JSON')

        # Admin bisa update status
        if user.is_admin_staff:
            action = body.get('action')
            valid_status = ['menunggu', 'disetujui', 'dipinjam', 'dikembalikan', 'ditolak', 'terlambat']

            if action == 'setujui' and borrow.status == 'menunggu':
                borrow.status = 'disetujui'
                borrow.approved_by = user
                borrow.item.stock_available -= borrow.quantity
                borrow.item.save()
                borrow.save()
                msg = 'Peminjaman disetujui'

            elif action == 'tolak' and borrow.status == 'menunggu':
                borrow.status = 'ditolak'
                borrow.admin_message = body.get('admin_message', '')
                borrow.save()
                msg = 'Peminjaman ditolak'

            elif action == 'pinjam' and borrow.status == 'disetujui':
                borrow.status = 'dipinjam'
                borrow.save()
                msg = 'Status diubah ke Sedang Dipinjam'

            elif action == 'kembali' and borrow.status in ['dipinjam', 'terlambat']:
                from django.utils import timezone
                borrow.status = 'dikembalikan'
                borrow.actual_return_date = timezone.now().date()
                borrow.item.stock_available += borrow.quantity
                borrow.item.save()
                borrow.save()
                msg = 'Alat berhasil dikembalikan'

            elif 'status' in body and body['status'] in valid_status:
                borrow.status = body['status']
                if 'admin_message' in body:
                    borrow.admin_message = body['admin_message']
                borrow.save()
                msg = f'Status diperbarui menjadi {borrow.status}'

            else:
                return json_error('Aksi tidak valid atau status tidak sesuai')

        else:
            # User biasa: hanya bisa perpanjang jika status dipinjam
            if body.get('action') == 'perpanjang' and borrow.status == 'dipinjam':
                borrow.return_date = borrow.return_date + datetime.timedelta(days=7)
                borrow.save()
                msg = 'Peminjaman berhasil diperpanjang 7 hari'
            else:
                return json_error('Aksi tidak diizinkan', 403)

        return JsonResponse({
            'success': True,
            'message': msg,
            'borrow': borrow_to_dict(borrow)
        })

    elif request.method == 'DELETE':
        if not user.is_admin_staff:
            return json_error('Hanya admin yang dapat menghapus peminjaman', 403)
        borrow_code = borrow.borrow_code
        borrow.delete()
        return JsonResponse({
            'success': True,
            'message': f'Peminjaman {borrow_code} berhasil dihapus'
        })

    return json_error('Method tidak diizinkan', 405)


# ─── AUTH API ──────────────────────────────────────────────────────────────────

@csrf_exempt
def api_login(request):
    """
    POST /api/auth/login/
    Body: { "username": "...", "password": "..." }
    """
    if request.method != 'POST':
        return json_error('Method tidak diizinkan', 405)

    try:
        body = json.loads(request.body)
    except json.JSONDecodeError:
        return json_error('Body harus berformat JSON')

    username = body.get('username', '')
    password = body.get('password', '')

    if not username or not password:
        return json_error('Username dan password wajib diisi')

    user = authenticate(request, username=username, password=password)
    if not user:
        return json_error('Username atau password salah', 401)

    return JsonResponse({
        'success': True,
        'message': 'Login berhasil',
        'user': {
            'id': user.id,
            'username': user.username,
            'full_name': user.get_full_name(),
            'email': user.email,
            'role': user.role,
            'nim_nip': user.nim_nip,
            'is_admin_staff': user.is_admin_staff,
        },
        'info': 'Gunakan Basic Auth (username:password) untuk endpoint yang memerlukan autentikasi'
    })


@csrf_exempt
def api_register(request):
    """
    POST /api/auth/register/
    Body: { "username": "...", "password": "...", "email": "...", "first_name": "...", "last_name": "...", "nim_nip": "...", "role": "mahasiswa" }
    """
    if request.method != 'POST':
        return json_error('Method tidak diizinkan', 405)

    try:
        body = json.loads(request.body)
    except json.JSONDecodeError:
        return json_error('Body harus berformat JSON')

    required = ['username', 'password']
    for field in required:
        if not body.get(field):
            return json_error(f'Field "{field}" wajib diisi')

    if User.objects.filter(username=body['username']).exists():
        return json_error(f'Username "{body["username"]}" sudah digunakan')

    user = User.objects.create_user(
        username=body['username'],
        password=body['password'],
        email=body.get('email', ''),
        first_name=body.get('first_name', ''),
        last_name=body.get('last_name', ''),
        role=body.get('role', 'mahasiswa'),
        nim_nip=body.get('nim_nip', ''),
        phone=body.get('phone', ''),
    )

    return JsonResponse({
        'success': True,
        'message': 'Registrasi berhasil',
        'user': {
            'id': user.id,
            'username': user.username,
            'full_name': user.get_full_name(),
            'email': user.email,
            'role': user.role,
            'nim_nip': user.nim_nip,
        }
    }, status=201)


@csrf_exempt
def api_profile(request):
    """
    GET /api/auth/profile/   → Data profil user yang sedang login
    """
    if request.method != 'GET':
        return json_error('Method tidak diizinkan', 405)

    user = get_request_user(request)
    if not user:
        return json_error('Autentikasi diperlukan', 401)

    return JsonResponse({
        'success': True,
        'user': {
            'id': user.id,
            'username': user.username,
            'full_name': user.get_full_name(),
            'email': user.email,
            'role': user.role,
            'nim_nip': user.nim_nip,
            'phone': user.phone,
            'is_admin_staff': user.is_admin_staff,
            'date_joined': user.date_joined.isoformat(),
        }
    })
