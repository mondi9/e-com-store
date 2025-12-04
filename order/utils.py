import requests
import uuid
from django.conf import settings
from .models import CustomerPayment
from django.utils.text import slugify



    # Initialize a Paystack transaction.
    # email: str - customer email
    # amount: Decimal or float - amount in Naira
    # reference: str - unique reference for transaction
    
def initiate_payment(email, amount, reference):
    url = f"{settings.PAYSTACK_BASE_URL}/transaction/initialize"
    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }
    # Paystack expects amount in kobo (Naira * 100)
    data = {
        "email": email,
        "amount": int(amount * 100),
        "reference": str(reference),
    }

    response = requests.post(url, json=data, headers=headers)

    try:
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"status": False, "message": str(e)}
    
    
def verify_payment(reference):
    
    ## Verify a payment on Paystack using the transaction reference

    url = f"{settings.PAYSTACK_BASE_URL}/transaction/verify/{reference}"
    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }
    response = requests.get(url, headers=headers)
    return response.json()




## Utility to create payment records
def create_payment(customer, order, amount, provider, reference=None):
    """
    Creates a payment record with the correct payment_type
    based on the provider.
    """
    if not reference:
        reference = str(uuid.uuid4())

    # Map providers to payment types
    payments_provider = {
        "paypal": "paypal",
        "paystack": "credit_card",   # Paystack uses cards
        "bank": "bank_transfer"
    }

    # Pick correct type (fallback = paypal)
    payment_type = payments_provider.get(provider.lower(), "paypal")

    return CustomerPayment.objects.create(
        customer=customer,
        order=order,
        amount=amount,
        provider=provider,
        payment_type=payment_type,   # auto assigned
        reference=reference
)
def generate_unique_slug(model_class, value, instance_id=None):
    
    base_slug = slugify(value) or "category"
    slug = base_slug
    counter = 1

    # Keep checking until we find a unique slug
    while model_class.objects.filter(slug=slug).exclude(pk=instance_id).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
    return slug