# from django.db.models import Sum
# from cart.models import Cart, CartItem
# from django.conf import settings
# from django.db.models import Sum
# from cart.models import CartItem

# def cart_item_count(request):
#     count = 0

#     if request.user.is_authenticated:
#         try:
#             customer = request.user.customer
#             cart = getattr(customer, 'cart', None)

#             if cart:
#                 result = CartItem.objects.filter(cart=cart).aggregate(total=Sum('quantity'))
#                 count = result['total'] or 0
#         except Exception as e:
#             # Optional: log error or silently fail
#             count = 0

#     return {'cart_item_count': count}

from django.db.models import Sum
from cart.models import CartItem

def cart_item_count(request):
    if request.user.is_authenticated and hasattr(request.user, 'customer'):
        cart = getattr(request.user.customer, 'cart', None)
        if cart:
            return {
                'cart_item_count': CartItem.objects.filter(cart=cart)
                                                   .aggregate(total=Sum('quantity'))['total'] or 0
            }
    return {'cart_item_count': 0}
