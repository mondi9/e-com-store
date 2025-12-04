from django.contrib import admin

from .models import Order, OrderItem, PaymentDetails,CustomerPayment
# Register your models here.
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(PaymentDetails)
# Register your models here.

# register customer payment model to the admin site
class CustomerPaymentAdmin(admin.ModelAdmin):
    list_display = (
        'id', 
        'customer', 
        'amount', 
        'payment_type',
        'provider',
        'account', 
        'payment_date', 
        'updated_date', 
        'status'
    )
    list_filter = ('payment_type', 'provider', 'status')
    search_fields = ('amount','payment_type', 'provider', 'account')
    list_editable = ('status',)
    readonly_fields = ('payment_date', 'updated_date')
    ordering = ('-payment_date',)
    
    
    
admin.site.register(CustomerPayment, CustomerPaymentAdmin)
