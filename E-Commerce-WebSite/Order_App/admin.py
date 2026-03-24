from django.contrib import admin
from .models import Order, OrderProduct, Payment



@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'payment_id',
        'user',
        'payment_method',
        'amount_paid',
        'status',
        'created_at'
    )
    list_filter = ('status', 'payment_method')
    search_fields = ('payment_id', 'user__email')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number',
        'user',
        'first_name',
        'phone',
        'order_total',
        'status',
        'is_ordered',
        'created_at'
    )
    list_filter = ('status', 'is_ordered')
    search_fields = ('order_number', 'first_name', 'email')


@admin.register(OrderProduct)
class OrderProductAdmin(admin.ModelAdmin):
    list_display = (
        'order',
        'product',
        'user',
        'quantity',
        'product_price',
        'ordered',
        'created_at'
    )
    list_filter = ('ordered',)