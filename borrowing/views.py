from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Count
from django.core.paginator import Paginator
from .models import Item, Borrow, Notification
from accounts.models import User
import datetime


def landing(request):
    items = Item.objects.filter(stock_available__gt=0)[:6]
    total_items = Item.objects.count()
    total_borrows = Borrow.objects.filter(status='dikembalikan').count()
    total_users = User.objects.filter(role='mahasiswa').count()
    return render(request, 'iborrow/landing.html', {
        'items': items,
        'total_items': total_items,
        'total_borrows': total_borrows,
        'total_users': total_users,
    })


@login_required
def dashboard(request):
    user = request.user
    if user.is_admin_staff:
        return redirect('admin_dashboard')

    active_borrows = Borrow.objects.filter(user=user, status__in=['disetujui', 'dipinjam']).count()
    pending_borrows = Borrow.objects.filter(user=user, status='menunggu').count()
    total_borrows = Borrow.objects.filter(user=user).count()
    latest_borrows = Borrow.objects.filter(user=user).select_related('item')[:5]
    notifications = Notification.objects.filter(user=user, is_read=False)[:5]

    return render(request, 'iborrow/dashboard.html', {
        'active_borrows': active_borrows,
        'pending_borrows': pending_borrows,
        'total_borrows': total_borrows,
        'latest_borrows': latest_borrows,
        'notifications': notifications,
    })


@login_required
def items_list(request):
    items = Item.objects.all()
    search = request.GET.get('search', '')
    category = request.GET.get('category', '')

    if search:
        items = items.filter(Q(name__icontains=search) | Q(code__icontains=search))
    if category:
        items = items.filter(category=category)

    paginator = Paginator(items, 12)
    page = request.GET.get('page', 1)
    items_page = paginator.get_page(page)

    categories = Item.CATEGORY_CHOICES
    return render(request, 'iborrow/items.html', {
        'items': items_page,
        'categories': categories,
        'search': search,
        'selected_category': category,
    })


@login_required
def borrow_form(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    if not item.is_available:
        messages.error(request, 'Alat ini sedang tidak tersedia.')
        return redirect('items_list')

    if request.method == 'POST':
        borrow_date = request.POST.get('borrow_date')
        return_date = request.POST.get('return_date')
        purpose = request.POST.get('purpose')
        quantity = int(request.POST.get('quantity', 1))

        if not all([borrow_date, return_date, purpose]):
            messages.error(request, 'Semua field wajib diisi.')
            return render(request, 'iborrow/borrow_form.html', {'item': item})

        borrow_date = datetime.date.fromisoformat(borrow_date)
        return_date = datetime.date.fromisoformat(return_date)

        if return_date <= borrow_date:
            messages.error(request, 'Tanggal kembali harus setelah tanggal pinjam.')
            return render(request, 'iborrow/borrow_form.html', {'item': item})

        if quantity > item.stock_available:
            messages.error(request, f'Stok tersedia hanya {item.stock_available}.')
            return render(request, 'iborrow/borrow_form.html', {'item': item})

        borrow = Borrow.objects.create(
            user=request.user,
            item=item,
            quantity=quantity,
            borrow_date=borrow_date,
            return_date=return_date,
            purpose=purpose,
        )

        Notification.objects.create(
            user=request.user,
            title='Permohonan Peminjaman Dikirim',
            message=f'Permohonan peminjaman {item.name} ({borrow.borrow_code}) sedang menunggu persetujuan.',
            borrow=borrow,
        )

        messages.success(request, f'Permohonan peminjaman {item.name} berhasil dikirim!')
        return redirect('my_borrows')

    return render(request, 'iborrow/borrow_form.html', {'item': item})


@login_required
def my_borrows(request):
    borrows = Borrow.objects.filter(user=request.user).select_related('item')
    status_filter = request.GET.get('status', '')
    if status_filter:
        borrows = borrows.filter(status=status_filter)

    paginator = Paginator(borrows, 10)
    page = request.GET.get('page', 1)
    borrows_page = paginator.get_page(page)

    return render(request, 'iborrow/my_borrows.html', {
        'borrows': borrows_page,
        'status_choices': Borrow.STATUS_CHOICES,
        'selected_status': status_filter,
    })


@login_required
def extend_borrow(request, borrow_id):
    borrow = get_object_or_404(Borrow, id=borrow_id, user=request.user)
    if borrow.status == 'dipinjam':
        borrow.return_date = borrow.return_date + datetime.timedelta(days=7)
        borrow.save()
        messages.success(request, 'Peminjaman berhasil diperpanjang 7 hari.')
    return redirect('my_borrows')


@login_required
def notifications_view(request):
    notifications = Notification.objects.filter(user=request.user)
    paginator = Paginator(notifications, 10)
    page = request.GET.get('page', 1)
    notif_page = paginator.get_page(page)
    return render(request, 'iborrow/notifications.html', {'notifications': notif_page})


@login_required
def mark_notification_read(request, notif_id):
    notif = get_object_or_404(Notification, id=notif_id, user=request.user)
    notif.is_read = True
    notif.save()
    return redirect('notifications')


# ─── ADMIN VIEWS ─────────────────────────────────────────────────────────────

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_admin_staff:
            messages.error(request, 'Anda tidak memiliki akses ke halaman ini.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def admin_dashboard(request):
    total_items = Item.objects.count()
    total_borrows = Borrow.objects.count()
    pending_borrows = Borrow.objects.filter(status='menunggu').count()
    active_borrows = Borrow.objects.filter(status__in=['disetujui', 'dipinjam']).count()
    total_users = User.objects.filter(role='mahasiswa').count()
    recent_borrows = Borrow.objects.select_related('user', 'item').order_by('-created_at')[:10]
    overdue_borrows = [b for b in Borrow.objects.filter(status='dipinjam') if b.is_overdue]

    return render(request, 'iborrow/admin/dashboard.html', {
        'total_items': total_items,
        'total_borrows': total_borrows,
        'pending_borrows': pending_borrows,
        'active_borrows': active_borrows,
        'total_users': total_users,
        'recent_borrows': recent_borrows,
        'overdue_count': len(overdue_borrows),
    })


@admin_required
def admin_items(request):
    items = Item.objects.all()
    search = request.GET.get('search', '')
    if search:
        items = items.filter(Q(name__icontains=search) | Q(code__icontains=search))
    paginator = Paginator(items, 15)
    page = request.GET.get('page', 1)
    return render(request, 'iborrow/admin/items.html', {
        'items': paginator.get_page(page),
        'search': search,
    })


@admin_required
def admin_item_create(request):
    if request.method == 'POST':
        Item.objects.create(
            code=request.POST['code'],
            name=request.POST['name'],
            category=request.POST['category'],
            description=request.POST.get('description', ''),
            stock_total=int(request.POST.get('stock_total', 1)),
            stock_available=int(request.POST.get('stock_total', 1)),
            condition=request.POST.get('condition', 'baik'),
            location=request.POST.get('location', ''),
        )
        messages.success(request, 'Alat berhasil ditambahkan.')
        return redirect('admin_items')
    return render(request, 'iborrow/admin/item_form.html', {
        'categories': Item.CATEGORY_CHOICES,
        'conditions': Item.CONDITION_CHOICES,
        'action': 'Tambah',
    })


@admin_required
def admin_item_edit(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    if request.method == 'POST':
        item.code = request.POST['code']
        item.name = request.POST['name']
        item.category = request.POST['category']
        item.description = request.POST.get('description', '')
        item.stock_total = int(request.POST.get('stock_total', 1))
        item.stock_available = int(request.POST.get('stock_available', 1))
        item.condition = request.POST.get('condition', 'baik')
        item.location = request.POST.get('location', '')
        item.save()
        messages.success(request, 'Alat berhasil diperbarui.')
        return redirect('admin_items')
    return render(request, 'iborrow/admin/item_form.html', {
        'item': item,
        'categories': Item.CATEGORY_CHOICES,
        'conditions': Item.CONDITION_CHOICES,
        'action': 'Edit',
    })


@admin_required
def admin_item_delete(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Alat berhasil dihapus.')
    return redirect('admin_items')


@admin_required
def admin_borrows(request):
    borrows = Borrow.objects.select_related('user', 'item').all()
    status_filter = request.GET.get('status', '')
    search = request.GET.get('search', '')
    if status_filter:
        borrows = borrows.filter(status=status_filter)
    if search:
        borrows = borrows.filter(
            Q(borrow_code__icontains=search) |
            Q(user__username__icontains=search) |
            Q(item__name__icontains=search)
        )
    paginator = Paginator(borrows, 15)
    page = request.GET.get('page', 1)
    return render(request, 'iborrow/admin/borrows.html', {
        'borrows': paginator.get_page(page),
        'status_choices': Borrow.STATUS_CHOICES,
        'selected_status': status_filter,
        'search': search,
    })


@admin_required
def admin_borrow_detail(request, borrow_id):
    borrow = get_object_or_404(Borrow, id=borrow_id)
    return render(request, 'iborrow/admin/borrow_detail.html', {'borrow': borrow})


@admin_required
def admin_borrow_action(request, borrow_id):
    borrow = get_object_or_404(Borrow, id=borrow_id)
    action = request.POST.get('action')

    if action == 'setujui' and borrow.status == 'menunggu':
        borrow.status = 'disetujui'
        borrow.approved_by = request.user
        borrow.item.stock_available -= borrow.quantity
        borrow.item.save()
        borrow.save()
        Notification.objects.create(
            user=borrow.user,
            title='Peminjaman Disetujui ✅',
            message=f'Permohonan {borrow.borrow_code} untuk {borrow.item.name} telah disetujui.',
            borrow=borrow,
        )
        messages.success(request, 'Peminjaman disetujui.')

    elif action == 'tolak' and borrow.status == 'menunggu':
        borrow.status = 'ditolak'
        borrow.save()
        Notification.objects.create(
            user=borrow.user,
            title='Peminjaman Ditolak ❌',
            message=f'Permohonan {borrow.borrow_code} untuk {borrow.item.name} ditolak.',
            borrow=borrow,
        )
        messages.success(request, 'Peminjaman ditolak.')

    elif action == 'pinjam' and borrow.status == 'disetujui':
        borrow.status = 'dipinjam'
        borrow.save()
        messages.success(request, 'Status diubah ke Sedang Dipinjam.')

    elif action == 'kembali' and borrow.status in ['dipinjam', 'terlambat']:
        borrow.status = 'dikembalikan'
        borrow.actual_return_date = timezone.now().date()
        borrow.item.stock_available += borrow.quantity
        borrow.item.save()
        borrow.save()
        Notification.objects.create(
            user=borrow.user,
            title='Peminjaman Dikembalikan 🔄',
            message=f'Alat {borrow.item.name} ({borrow.borrow_code}) telah dikembalikan.',
            borrow=borrow,
        )
        messages.success(request, 'Alat berhasil dikembalikan.')

    return redirect('admin_borrow_detail', borrow_id=borrow_id)


@admin_required
def admin_users(request):
    users = User.objects.all()
    search = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    if search:
        users = users.filter(Q(username__icontains=search) | Q(first_name__icontains=search))
    if role_filter:
        users = users.filter(role=role_filter)
    paginator = Paginator(users, 15)
    page = request.GET.get('page', 1)
    return render(request, 'iborrow/admin/users.html', {
        'users': paginator.get_page(page),
        'search': search,
        'role_filter': role_filter,
    })
