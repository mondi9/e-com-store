from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from .models import Customer, SellerProfile
from cart.models import Cart
from cart.models import CartItem
from product.models import Product
from django.db.models import Q

# Signal to create a Customer instance when a User is created

@receiver(post_save, sender=User)
def create_customer_and_cart(sender, instance, created, **kwargs):
    if created:
        # Create Customer
        customer = Customer.objects.create(
            user=instance,
            email=instance.email or f"{instance.username}@temp.com",
            phone=f"0000000000{instance.id}",
            first_name='',
            last_name='',
            gender=''
        )
        
        # Create Cart if not exists
        cart, _ = Cart.objects.get_or_create(customer=customer)

        # Auto-clean orphaned cart items
        CartItem.objects.filter(
            Q(cart=cart),
            ~Q(product__in=Product.objects.all())
        ).delete()

        # Send Welcome Email
        send_mail(
            subject="Welcome to E-Trade-Bata Store!",
            message="Thank you for registering! Your account has been created. Please log in and complete your profile.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer.email],
            fail_silently=True
        )

@receiver(post_save, sender=User)
def save_customer_profile(sender, instance, **kwargs):
    if hasattr(instance, 'customer'):
        instance.customer.save()
        
        

@receiver(post_save, sender=SellerProfile)
def notify_seller_approval(sender, instance, created, **kwargs):
    """
    Sends an email to seller when admin changes their status to approved.
    """
    if not created:  # Only run for updates, not when first created
        if instance.status == 'approved':
            send_mail(
                subject="Your Seller Account is Approved 🎉",
                message=f"Hi {instance.customer.user.username},\n\n"
                        "Your seller account has been approved! "
                        "You can now start adding your products in your dashboard.\n\n"
                        "Thank you for joining our marketplace!",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[instance.customer.email],
                fail_silently=True
                )