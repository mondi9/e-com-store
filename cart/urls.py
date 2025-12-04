from django.urls import path
from .import views 


urlpatterns = [
    path('cart/', views.cart_list_view, name='cart_list_view'),  # Cart view
    path('add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),    # Add to cart
    path('cart/update/<int:item_id>/', views.update_cat_item_quantity, name='update_cat_item_quantity'),  # Update cart item
    path('cart/remove/<int:item_id>/', views.remove_cat_item, name='remove_cat_item'),  # Remove cart item
    #path('cart/checkout/', views.checkout_view, name='checkout_view'),  # Checkout view
    # path('cart/clear/', views.clear_cart, name='clear_cart'),  # Clear cart
]