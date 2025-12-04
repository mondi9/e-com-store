from django.urls import path
from . import views

urlpatterns = [
    path('order/', views.order, name='order'),  # Order page
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),#order details
    path('order/checkout/', views.checkout, name='checkout'),  # Checkout page
   # path('order/payment/', views.payment, name='payment'),  # Payment page
    path('order/payment/<int:order_id>/',views.payment, name='payment'),
    path('order/success/<int:order_id>/', views.success, name='success'),  # Success page after payment
]