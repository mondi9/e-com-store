from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # Home page
    # Dashboard page this where to tis display user profile
    path('dashboard/', views.user_customer_dashboard, name='user_customer_dashboard'),  
    path('profile/edit/', views.edit_customer_profile, name='edit_customer_profile'), 
    path('become_seller/', views.become_seller, name='become_seller'),  # Become a seller page # User profile update page
    path('dashboard/order-statistics/', views.cust_prod_ord_staticistics, name='cust_prod_ord_staticistics'), # customer product order staticistics partial view
    path('dashboard/orders/<str:status>/', views.customer_order_list, name='customer_order_list'),
    path('helper_center/', views.help_index, name='help_index'),
    path('helper_center/contact/', views.contact, name='contact'),
    path('helper_center/terms_condition/', views.terms_condition, name='terms_condition'),
    path('helper_center/privacy/', views.privacy, name='privacy'),
    path('helper_center/shipping/', views.shipping, name='shipping'),
    path('helper_center/refund/', views.refund, name='refund'),
    path('helper_center/payment_options/', views.payment_options, name='payment_options'),
    path('helper_center/search/', views.faq_search, name='faq_search'),
    path('helper_center/cancel_order/', views.cancel_order, name='cancel_order'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)