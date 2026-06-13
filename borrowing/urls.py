from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    path('', views.landing, name='landing'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('items/', views.items_list, name='items_list'),
    path('borrow/<int:item_id>/', views.borrow_form, name='borrow_form'),
    path('my-borrows/', views.my_borrows, name='my_borrows'),
    path('my-borrows/<int:borrow_id>/extend/', views.extend_borrow, name='extend_borrow'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/<int:notif_id>/read/', views.mark_notification_read, name='mark_read'),

    # Admin
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/items/', views.admin_items, name='admin_items'),
    path('admin-panel/items/create/', views.admin_item_create, name='admin_item_create'),
    path('admin-panel/items/<int:item_id>/edit/', views.admin_item_edit, name='admin_item_edit'),
    path('admin-panel/items/<int:item_id>/delete/', views.admin_item_delete, name='admin_item_delete'),
    path('admin-panel/borrows/', views.admin_borrows, name='admin_borrows'),
    path('admin-panel/borrows/<int:borrow_id>/', views.admin_borrow_detail, name='admin_borrow_detail'),
    path('admin-panel/borrows/<int:borrow_id>/action/', views.admin_borrow_action, name='admin_borrow_action'),
    path('admin-panel/users/', views.admin_users, name='admin_users'),

    # ─── REST API Endpoints ───────────────────────────────────────────
    # Items CRUD
    path('api/items/', api_views.api_items, name='api_items'),
    path('api/items/<int:item_id>/', api_views.api_item_detail, name='api_item_detail'),

    # Borrows CRUD
    path('api/borrows/', api_views.api_borrows, name='api_borrows'),
    path('api/borrows/<int:borrow_id>/', api_views.api_borrow_detail, name='api_borrow_detail'),

    # Auth
    path('api/auth/login/', api_views.api_login, name='api_login'),
    path('api/auth/register/', api_views.api_register, name='api_register'),
    path('api/auth/profile/', api_views.api_profile, name='api_profile'),
]
