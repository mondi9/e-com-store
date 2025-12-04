from django.contrib import admin

# Register your models here.
from .models import Cart, CartItem


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer')
    search_fields = ('customer_first_name', 'customerlast_name', 'customer_email')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'cart', 'product', 'quantity')
    list_filter = ('product',)
    search_fields = ('product_name', 'cartcustomer_email')