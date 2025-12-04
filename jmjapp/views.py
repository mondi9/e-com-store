from unicodedata import category
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
# from django.utils.http import urlsafe_base64_decode
# from django.contrib.auth.models import User
# from django.contrib.auth.tokens import default_token_generator
from .models import Customer, FAQ
from product.models import Product, ProductCategory
from .forms import CustomerUserProfileForm
from django.contrib import messages
from .forms import SellerProfileForm
from .models import SellerProfile
from django.contrib.auth.decorators import user_passes_test
from django.core.mail import mail_admins
from order.models import Order,CustomerPayment
from django.db.models import Count, Q
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.http import HttpResponse

def home(request):
    # Get all active products ordered by category + product name
    products_qs = (
        Product.objects.filter(is_sold=False)
        .select_related('category')
        .order_by('category__name', 'name')
    )

    paginator = Paginator(products_qs, 6)  # 7 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = ProductCategory.objects.exclude(name="Uncategorized")[:6]

    context = {
        "products": page_obj,       
        "categories": categories,
    }

    # If it's an HTMX load (ajax)
    if request.headers.get("HX-Request"):
        return render(request, "partials/my_product_list.html", context)

    # load Normal full-page render
    return render(request, "jmjapp/home.html", context)
#--------------------------------------------------------------------------------

# @login_required
# def user_customer_dashboard(request):
#     user = request.user
#     customer = get_object_or_404(Customer, user=user)

#     # ✅ Show one-time approval message
#     if hasattr(customer, 'sellerprofile') and customer.sellerprofile.notify_on_approval:
#         messages.success(request, "🎉 You have been approved as a seller! You can now start selling.")
#         customer.sellerprofile.notify_on_approval = False  # clear flag so message only shows once
#         customer.sellerprofile.save()

#     products = Product.objects.filter(seller=customer)
#     payments = CustomerPayment.objects.filter(customer=customer).order_by('-payment_date')[:5]

#     # defaults (avoid UnboundLocalError)
#     seller_products = []
#     recent_product = None
#     product_count = 0
#     is_seller = False
#     paid_orders = 0
#     pending_orders = 0
#     failed_orders = 0

#     # only fetch seller products if approved
#     if hasattr(customer, 'sellerprofile') and customer.sellerprofile.status == 'approved':
#         is_seller = True
#         seller_products = products.order_by('-created_date')
#         product_count = seller_products.count()
#         recent_product = seller_products.first()

#         # order stats (apply to all customers, not just sellers)
#         order_stats = Order.objects.filter(customer=customer).aggregate(
#             paid_orders_count=Count('id', filter=Q(payments__status='success'), distinct=True),
#             pending_orders_count=Count('id', filter=Q(payments__status='pending'), distinct=True),
#             failed_orders_count=Count('id', filter=Q(payments__status='failed'), distinct=True),
#         )
#         paid_orders = order_stats['paid_orders_count']
#         pending_orders = order_stats['pending_orders_count']
#         failed_orders = order_stats['failed_orders_count']

#     context = {
#         'customer': customer,
#         'products': products,
#         'payments': payments,
#         'is_seller': is_seller,
#         'seller_products': seller_products,
#         'product_count': product_count,
#         'recent_product': recent_product,
#         'paid_orders': paid_orders,
#         'pending_orders': pending_orders,
#         'failed_orders': failed_orders,
#         'all_orders': Order.objects.filter(customer=customer).order_by('-order_date')[:10],
#     }
#     return render(request, 'jmjapp/user_customer_dashboard.html', context)
@login_required
def user_customer_dashboard(request):
    user = request.user
    # Use get_or_create to ensure a Customer exists
    customer, created = Customer.objects.get_or_create(
        user=user,
        defaults={
            'email': user.email or f"{user.username}@temp.com",
            'phone': f"0000000000{user.id}",
            'first_name': '',
            'last_name': '',
            'gender': ''
        }
    )

    products = Product.objects.filter(seller=customer)
    payments = CustomerPayment.objects.filter(customer=customer).order_by('-payment_date')[:5]

    # defaults (avoid UnboundLocalError)
    seller_products = []
    recent_product = None
    product_count = 0
    is_seller = False
    paid_orders = 0
    pending_orders = 0
    failed_orders = 0

    # only fetch seller products if approved
    if hasattr(customer, 'sellerprofile') and customer.sellerprofile.status == 'approved':
        is_seller = True
        seller_products = products.order_by('-created_date')
        product_count = seller_products.count()
        recent_product = seller_products.first()

    # order stats (apply to all customers, not just sellers)
    order_stats = Order.objects.filter(customer=customer).aggregate(
        paid_orders_count=Count('id', filter=Q(payments__status='success'), distinct=True),
        pending_orders_count=Count('id', filter=Q(payments__status='pending'), distinct=True),
        failed_orders_count=Count('id', filter=Q(payments__status='failed'), distinct=True),
    )
    paid_orders = order_stats['paid_orders_count']
    pending_orders = order_stats['pending_orders_count']
    failed_orders = order_stats['failed_orders_count']

    context = {
        'customer': customer,
        'products': products,
        'payments': payments,
        'is_seller': is_seller,
        'seller_products': seller_products,
        'product_count': product_count,
        'recent_product': recent_product,
        'paid_orders': paid_orders,
        'pending_orders': pending_orders,
        'failed_orders': failed_orders,   
        'all_orders': Order.objects.filter(customer=customer).order_by('-order_date')[:10],
    }
    return render(request, 'jmjapp/user_customer_dashboard.html', context)

#---------------------------------------------------------------------------------
 # customer_product_order_staticistics view for order stats

@login_required
def cust_prod_ord_staticistics(request):
    customer = request.user.customer
    order_stats = Order.objects.filter(customer=customer).aggregate(
        paid_orders=Count('id', filter=Q(status__iexact='paid')),
        pending_orders=Count('id', filter=Q(status__iexact='pending')),
        failed_orders=Count('id', filter=Q(status__iexact='failed')),
    )
    

    context = {
        'paid_orders': order_stats['paid_orders'],
        'pending_orders': order_stats['pending_orders'],
        'failed_orders': order_stats['failed_orders'],
    }
    return render(request, 'partials/_order_stats_partial.html', context)

#  ----------------------------------------------------------------------------------

    
@login_required
def edit_customer_profile(request):
    user = request.user
    customer, created = Customer.objects.get_or_create(user=user)

    form = CustomerUserProfileForm(request.POST or None, request.FILES or None, instance=customer)

    if form.is_valid():
        form.save()

        if customer.phone == "phone":
            messages.warning(request, "Phone number still needs to be updated.")
        else:
            messages.success(request, "Profile updated successfully.")
        return redirect('user_customer_dashboard')

    return render(request, 'jmjapp/profile_update.html', {'form': form})

# run update here
@login_required
def become_seller(request):
    customer = request.user.customer
    existing_profile = getattr(customer, 'sellerprofile', None)

    if existing_profile:
        if existing_profile.status == 'approved':
            messages.warning(request, "You are already an approved seller.")
        else:
            messages.info(request, "Your seller application is still pending approval.")
        return redirect('home')  # Could also redirect to a dashboard if you have one

    if request.method == 'POST':
        form = SellerProfileForm(request.POST, request.FILES)
        if form.is_valid():
            seller_profile = form.save(commit=False)
            seller_profile.customer = customer
            seller_profile.status = 'pending'  # Admin must approve
            seller_profile.save()
            
            # Prepare detailed email for admins
            email_body = (
                f"New seller application submitted.\n\n"
                f"User: {request.user.username} (ID: {request.user.id})\n"
                f"Full Name: {customer.first_name} {customer.last_name}\n"
                f"Email: {customer.email}\n"
                f"Phone: {customer.phone}\n"
                f"Business Name: {seller_profile.business_name}\n"
                f"Business Address: {seller_profile.business_address}\n"
                f"Website: {seller_profile.website or 'Not provided'}\n"
                f"Status: Pending Approval\n\n"
                f"Login to the admin panel to review."
            )

            mail_admins(
                subject="New Seller Application",
                message=email_body,
            )
            
            messages.success(request, "Your seller application has been submitted for review.")
            return redirect('home')
    else:
        form = SellerProfileForm()

    return render(request, 'jmjapp/become_seller.html', {
        'title': 'Become a Seller',
        'form': form
    })
    
    



# Only staff/admin can approve
@user_passes_test(lambda u: u.is_staff)
def approve_seller(request, seller_id):
    seller = get_object_or_404(SellerProfile, id=seller_id)
    seller.status = 'approved'
    seller.notify_on_approval = True  # set flag
    seller.save()

    messages.success(request, f"Seller '{seller.business_name}' has been approved.")
    return redirect('admin_seller_list')

def help_index(request):
    faqs = FAQ.objects.all()
    return render(request, 'jmjapp/helper_center/help_index.html' , {'faqs': faqs})

def contact(request):
    if request.method == 'POST':
        # Process contact form submission here
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        send_mail(f'Contact Form Submission from {name}',message, email, {'micahmondison9@gmail.com'}, fail_silently=False)
        # For simplicity, we'll just print the message to console
        print(f"Contact form submitted by {name} ({email}): {message}")
        HttpResponse(request, "We received your mail. Thank you! Our team will reach out.")
        return redirect('contact')
    return render(request, 'jmjapp/helper_center/contact.html')

def terms_condition(request):
    return render(request, 'jmjapp/helper_center/terms_condition.html')

def privacy(request):
    return render(request, 'jmjapp/helper_center/privacy.html')

def shipping(request):
    return render(request, 'jmjapp/helper_center/shipping.html')

def refund(request):
    return render(request, 'jmjapp/helper_center/refund.html')

def payment_options(request):
    return render(request, 'jmjapp/helper_center/payment_options.html')

# htmx FAQ search view
def faq_search(request):
    q = request.GET.get('q', '')
    faqs = FAQ.objects.filter(question__icontains=q)
    return render(request, 'jmjapp/helper_center/faq_search.html', {'faqs': faqs})

def cancel_order(request):
    return render(request, 'jmjapp/helper_center/cancel_order.html')


@login_required
def customer_order_list(request, status):
    customer = request.user.customer
    orders = Order.objects.filter(customer=customer, status__iexact=status).order_by('-order_date')
    return render(request, 'partials/_order_list_partial.html', {
        'orders':orders,
        'status':status})
