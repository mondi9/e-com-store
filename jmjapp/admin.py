# from pyexpat import model
from django.contrib import admin
from .models import Customer,SellerProfile
from django.utils.html import format_html
from .models import FAQ

# Register your models here.

class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        'id', 
        'first_name', 
        'last_name', 
        'email',
        'phone',
        'gender',
        'status', 
        'is_seller',
        'verification',
        'created_date'
    )
    list_filter = ('status', 'gender', 'is_seller', 'verification', 'created_date')
    search_fields = ('first_name', 'last_name', 'email', 'phone')
    list_editable = ('status', 'is_seller', 'verification')
    readonly_fields = ('created_date',)
    ordering = ('-created_date',)  
admin.site.register(Customer,CustomerAdmin) 



@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'customer', 'colored_status', 'created_at')
    list_filter = ('status',)
    actions = ['approve_sellers', 'reject_sellers']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.order_by('status', '-created_at')

    def changelist_view(self, request, extra_context=None):
        if not request.GET.get('status__exact'):
            q = request.GET.copy()
            q['status__exact'] = 'pending'
            request.GET = q
            request.META['QUERY_STRING'] = request.GET.urlencode()
        return super().changelist_view(request, extra_context=extra_context)

    @admin.action(description='Approve selected sellers')
    def approve_sellers(self, request, queryset):
        updated = queryset.update(status='approved')
        self.message_user(request, f"{updated} seller(s) approved.")

    @admin.action(description='Reject selected sellers')
    def reject_sellers(self, request, queryset):
        updated = queryset.update(status='rejected')
        self.message_user(request, f"{updated} seller(s) rejected.")

    @admin.display(description='Status', ordering='status')
    def colored_status(self, obj):
        color_map = {
            'pending': 'orange',
            'approved': 'green',
            'rejected': 'red',
        }
        return format_html(
            '<span style="color: {};">{}</span>',
            color_map.get(obj.status, 'black'),
            obj.get_status_display()
            )
    
class FAQAdmin(admin.ModelAdmin):
        list_display = ('question', 'answer')
    
admin.site.register(FAQ,FAQAdmin)