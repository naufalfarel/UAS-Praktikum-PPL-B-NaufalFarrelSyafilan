from django.contrib import admin
from .models import Item, Borrow, Notification

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'category', 'stock_total', 'stock_available', 'condition']
    list_filter = ['category', 'condition']
    search_fields = ['code', 'name']

@admin.register(Borrow)
class BorrowAdmin(admin.ModelAdmin):
    list_display = ['borrow_code', 'user', 'item', 'status', 'borrow_date', 'return_date']
    list_filter = ['status']
    search_fields = ['borrow_code', 'user__username']

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'is_read', 'created_at']
    list_filter = ['is_read']
