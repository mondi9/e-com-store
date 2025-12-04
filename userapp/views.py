from django.shortcuts import render, redirect,get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.models import User
from .forms import CustomerUserRegisterForm
from django.contrib import messages 
from django.contrib.auth.views import LogoutView


from django.utils.http import urlsafe_base64_decode,urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.template.loader import render_to_string
from django.core.mail import send_mail

from django.contrib import messages
from product.models import Product
from django.contrib.auth.decorators import login_required
from .forms import ContactSellerForm
from django.conf import settings

from django.contrib.auth import get_user_model
from collections import defaultdict


class CustomLogoutView(LogoutView):
    def dispatch(self, request, *args, **kwargs):
        messages.success(request, "You have been logged out successfully.")
        return super().dispatch(request, *args, **kwargs)
    
    
    
#logout confirmation view
def logout_confirm(request):
    return render(request, 'userapp/logout_confirmation.html')
    
# # It will display a registration form and save the user to the database if the form is valid
# #register view for customer or user
def signup_view(request):
    if request.method == 'POST':
        form = CustomerUserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()

            # Generate token and UID
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            verify_url = f"http://{request.get_host()}/verify-email/{uid}/{token}/"

            # Compose and send email
            subject = "Verify Your Email"
            message = render_to_string('userapp/email_verification.html', {
                'user': user,
                'verify_url': verify_url,
                'domain': request.get_host(),
            })

            send_mail(
                subject,
                message,
                'noreply@jmjstore.com',
                [user.email],
                fail_silently=True
            )

            messages.success(
                request,
                f'Your account has been created successfully, {user.username}! '
                'Please check your email to verify your account.'
            )
            return redirect('login')
        else:
            print(form.errors)
    else:
        form = CustomerUserRegisterForm()

    return render(request, 'userapp/register.html', {'form': form})
# # This is to handle user registration and send a verification email
# # It will send an email to the user with a verification link
# # This is to send an email to the user after registration

def verify_email_view(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True  # Allow login after verification
        user.save()
        messages.success(request, "Your email has been verified. You can now log in.")
        return redirect('login')
    else:
        messages.error(request, "The verification link is invalid or has expired.")
        return render(request, 'userapp/email_verification_failed.html')  # Use a new template for failure
    
    
@login_required
def contact_seller_view(request, product_id):
    products = get_object_or_404(Product, pk=product_id)
    if request.method == 'POST':
        form = ContactSellerForm(request.POST)
        if form.is_valid():
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']

            # Assuming product has a seller with an email
            seller_email =  products.seller.user.email if hasattr(products, 'seller') else 'seller@example.com'

            full_message = f"Message about product: {products.name}\n\n{message}\n\nFrom: {request.user.username}"

            send_mail(
                subject,
                full_message,
                settings.DEFAULT_FROM_EMAIL,
                [seller_email],
                fail_silently=True
            )

            messages.success(request, "Your message has been sent to the seller.")
            return redirect('product_details', product_pk=product_id)
    else:
        form = ContactSellerForm()

    return render(request, 'userapp/contact_seller.html', {
        'form': form,
        'products': products
    })
    
    
    
    
    
    
def test_email_view(request):
    subject = "Test Email from Django"
    message = "This is a test email sent from Django using Gmail SMTP."
    from_email = None  # uses DEFAULT_FROM_EMAIL from settings
    recipient_list = ['osisogoo@gmail.com']  # change this to your test email

    try:
        send_mail(subject, message, from_email, recipient_list)
        return HttpResponse("Email sent successfully!")
    except Exception as e:
        return HttpResponse(f"Failed to send email: {str(e)}")
    
    

User = get_user_model()

def duplicate_users_view(request):
    email_map = defaultdict(list)

    for user in User.objects.all().only('id', 'username', 'email', 'date_joined'):
        email = user.email.lower().strip() if user.email else None
        if email:
            email_map[email].append(user)

    # Only keep duplicates
    duplicates = {email: users for email, users in email_map.items() if len(users) > 1}
    context = {
        'duplicates': duplicates,
    }
    return render(request, 'userapp/duplicates_email.html', context)