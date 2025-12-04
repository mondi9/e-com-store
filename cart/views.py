from django.shortcuts import render

# Create your views here.
from pyexpat.errors import messages
from django.shortcuts import render ,redirect, get_object_or_404
from django.contrib import messages  
from django.db.models import F, Sum, Count
from django.http import HttpResponse
from .models import Cart, CartItem
from django.contrib.auth.decorators import login_required
from product.models import Product

# Create your views here.

@login_required
def cart_list_view(request):
    cart = Cart.objects.filter(customer=request.user.customer).first()    
    if not cart:
        return render(request, 'cart/cart_list_view.html', {
            'cart': None,
            'cart_items': [],
            'total_price': 0,
            'cart_count': 0,   # 🔹 show 0 if empty
        })
        
    cart_items = CartItem.objects.filter(cart=cart).select_related('product')
    
    total_amount = cart_items.aggregate(
        total=Sum(F('quantity') * F('product__price'))
    )['total'] or 0

    cart_count = cart_items.aggregate(
        total=Sum('quantity')
    )['total'] or 0   # 🔹 number of items (sums quantity, not just rows)

    context = {
        'cart': cart,
        'cart_items': cart_items,
        'total_amount': total_amount,
        'cart_count': cart_count,   # 🔹 add this to context
    }
    
    return render(request, 'cart/cart_list_view.html', context)


@login_required
def add_to_cart(request, product_id):
    if request.method == 'POST':
        product_id = request.POST.get('product_id') or product_id # fallback if missing
        try:
            product = Product.objects.get(pk=product_id)
        except (Product.DoesNotExist, ValueError, TypeError):
            messages.error(request, "Invalid product.")
            return redirect('product_list')  #  product list URL name

        quantity = int(request.POST.get('quantity', 1))
        if quantity < 1:
            messages.error(request, "Quantity must be at least 1.")
            return redirect('product_detail', pk=product_id)
        
        customer = request.user.customer
        cart, _ = Cart.objects.get_or_create(customer=customer)

        # Clean up orphaned items (product deleted or null)
        CartItem.objects.filter(cart=cart, product__isnull=True).delete()
        # Get or create the CartItem for the product in the cart
        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)

        if not created:
            cart_item.quantity += quantity
        else:
            cart_item.quantity = quantity

        cart_item.save()
        messages.success(request, "Item added to cart." if created else "Item quantity updated.")
        return redirect('cart_list_view')  # Adjust as needed
    return HttpResponse("Invalid request method.")


# # updating the cart item quantity
def update_cat_item_quantity(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id)
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()
            messages.success(request, "Cart item updated successfully.")
            return redirect('cart_list_view')
    
        return HttpResponse("Invalid request method.")

# # removing the cart item quantity
def remove_cat_item(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id)
        cart_item.delete()
        messages.success(request, "Item removed from cart.")
        return redirect('cart_list_view')
    
    return HttpResponse("Invalid request method.")
