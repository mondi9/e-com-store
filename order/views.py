import stripe
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404, HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from .models import Order, OrderItem, PaymentDetails,CustomerPayment
from product.models import Product
from jmjapp.models import Customer 
from decimal import Decimal
from django.urls import reverse
from paypalcheckoutsdk.orders import OrdersCreateRequest
from paypal_config import paypal_client
from paypalcheckoutsdk.orders import OrdersCaptureRequest
import uuid
import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .utils import create_payment, initiate_payment, verify_payment


# configure stripe with your secret key
stripe.api_key = settings.STRIPE_SECRET_KEY




def payment_success(request, order_id):
    """
    Unified success page for all payment providers (Stripe, PayPal, COD).
    """
    order = get_object_or_404(Order, id=order_id)
    return render(request, "order/payment_success.html", {"order": order})


@login_required
def order(request):
    customer = get_object_or_404(Customer, user=request.user)
    orders = Order.objects.filter(customer=customer).order_by('-order_date')
    for order in orders:
        order_items = order.items.all()
        order.total_amount = sum(item.price * item.quantity for item in order_items)
    return render(request, 'order/order_list.html', {'orders': orders})



@login_required
def order_detail(request, order_id):
    customer = get_object_or_404(Customer, user=request.user)
    order = get_object_or_404(Order, id=order_id, customer=customer)
    order_items = order.items.all()
    total_amount = sum(item.price * item.quantity for item in order_items)
    order.total_amount = total_amount
    if not order_items:
        messages.warning(request, "No items found in this order.")
        return redirect('order')
    return render(request, 'order/order_details.html', {
        'order': order,
        'order_items': order_items,
        'total_amount': total_amount
    })


@login_required
def checkout(request):
    customer = get_object_or_404(Customer, user=request.user)
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        quantity = int(request.POST.get('quantity', 1))
        product = Product.objects.filter(id=product_id).first()
        if not product:
            messages.error(request, "Product not found.")
            return redirect('checkout')
        if quantity < 1:
            messages.error(request, "Quantity must be at least 1.")
            return redirect('checkout')
        if not customer.phone or not customer.address:
            messages.warning(request, "Please complete your profile before checking out.")
            return redirect('edit_customer_profile')

        order = Order.objects.create(
            customer=customer,
            phone=customer.phone,
            address=customer.address,
            status='pending'
        )
        OrderItem.objects.create(order=order, product=product, quantity=quantity, price=product.price)
        messages.success(request, "Checkout successful! Proceed to payment.")
        return redirect('payment', order_id=order.id)

    products = Product.objects.all()
    return render(request, 'order/checkout.html', {'products': products})


@login_required
def payment(request, order_id):
    customer = get_object_or_404(Customer, user=request.user)
    order = get_object_or_404(Order, id=order_id, customer=customer)
    order_items = OrderItem.objects.filter(order=order)
    total_amount = sum(item.get_total_price() for item in order_items)

    if request.method == 'POST':
        provider = request.POST.get('provider')
        if provider == 'cod':
            PaymentDetails.objects.create(order=order, amount=Decimal(total_amount), provider=provider, status='pending')
            order.status = 'cod_pending'
            order.save()
            messages.success(request, "Cash on Delivery selected. Your order is placed!")
            return redirect('success', order_id=order.id)
        elif provider == 'stripe':
            return redirect('stripe_checkout', order_id=order.id)
        elif provider == 'paypal':
            return redirect('paypal_checkout', order_id=order.id)
        ##################################################################
        elif provider == "paystack":   #  NEW Paystack integration
            email = request.user.email
            reference = str(uuid.uuid4())
            # Save payment record
            payment = create_payment(
                customer=request.user.customer,
                #order=order, # link to order if available
                order=order,
                amount=total_amount,
                provider=provider,
                reference=reference,
                #payment_type='paystack' # auto assigned which remove paypal as defualt payment provide
            )
            # Initiate Paystack payment
            response = initiate_payment(email, int(total_amount), reference)
            # If success, redirect to Paystack checkout
            if response.get("status"):
               return redirect(response["data"]["authorization_url"])

            # If failure, mark payment as failed + send message
            payment.status = "failed"
            payment.save(update_fields=["status"])

            messages.error(request, response.get("message", "Something went wrong"))
            return redirect("order_detail", order_id=order.id)

        ###############################################################################
        else:
            messages.error(request, "Invalid payment provider selected.")

    return render(request, 'order/payment.html', {'order': order, 'order_items': order_items, 'total': total_amount})


@login_required
def success(request, order_id):
    """Unified success page"""
    customer = get_object_or_404(Customer, user=request.user)
    order = get_object_or_404(Order, id=order_id, customer=customer)
    return render(request, 'order/success.html', {'order': order})


###################################################################
# COD
###################################################################
@login_required
def cod_payment(request, order_id):
    customer = get_object_or_404(Customer, user=request.user)
    order = get_object_or_404(Order, id=order_id, customer=customer)
    if request.method == 'POST':
        if not PaymentDetails.objects.filter(order=order, provider="cod").exists():
            PaymentDetails.objects.create(order=order, amount=order.get_total_amount(), provider="cod", status="pending")
        order.status = 'processing'
        order.save()
        messages.success(request, "Order placed with Cash on Delivery.")
        return redirect('success', order_id=order.id)
    return render(request, "order/cod_payment.html", {"order": order})


###################################################################
# Stripe
###################################################################
@login_required
def stripe_checkout(request, order_id):
    customer = get_object_or_404(Customer, user=request.user)
    order = get_object_or_404(Order, id=order_id, customer=customer)
    order_items = OrderItem.objects.filter(order=order)
    total_amount = sum(item.get_total_price() for item in order_items)

    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[{
            "price_data": {"currency": "usd", "product_data": {"name": f"Order {order.id}"}, "unit_amount": int(total_amount * 100)},
            "quantity": 1,
        }],
        mode="payment",
        success_url=request.build_absolute_uri(reverse("stripe_success", args=[order.id])) + "?session_id={CHECKOUT_SESSION_ID}",
        cancel_url=request.build_absolute_uri(reverse("stripe_cancel", args=[order.id])),
        metadata={"order_id": str(order.id)},
    )
    return redirect(session.url, code=303)


@login_required
def stripe_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer__user=request.user)
    if not PaymentDetails.objects.filter(order=order, provider="stripe", status="completed").exists():
        PaymentDetails.objects.create(order=order, amount=order.get_total_amount(), provider="stripe", status="completed")
    order.status = "paid"
    order.save()
    return redirect("success", order_id=order.id)


@login_required
def stripe_cancel(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer__user=request.user)
    messages.warning(request, "Payment canceled. You can try again.")
    return render(request, "order/cancel.html", {"order": order})


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.error.SignatureVerificationError):
        return HttpResponse(status=400)

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        order_id = session["metadata"]["order_id"]
        order = Order.objects.get(id=order_id)
        order_items = order.items.all()
        total_amount = sum(item.get_total_price() for item in order_items)
        if not PaymentDetails.objects.filter(order=order, provider="stripe", status="completed").exists():
            PaymentDetails.objects.create(order=order, amount=total_amount, provider="stripe", status="completed")
        order.status = "paid"
        order.save()
    return HttpResponse(status=200)


###################################################################
# PayPal
###################################################################
@login_required
def paypal_checkout(request, order_id):
    customer = get_object_or_404(Customer, user=request.user)
    order = get_object_or_404(Order, id=order_id, customer=customer)
    order_items = OrderItem.objects.filter(order=order)
    total_amount = sum(item.get_total_price() for item in order_items)

    request_order = OrdersCreateRequest()
    request_order.prefer('return=representation')
    request_order.request_body({
        "intent": "CAPTURE",
        "purchase_units": [{
            "reference_id": str(order.id),
            "amount": {"currency_code": "USD", "value": str(total_amount)}
        }],
        "application_context": {
            "return_url": request.build_absolute_uri(reverse("paypal_success", args=[order.id])),
            "cancel_url": request.build_absolute_uri(reverse("paypal_cancel", args=[order.id])),
        }
    })

    try:
        response = paypal_client.execute(request_order)
        for link in response.result.links:
            if link.rel == "approve":
                return redirect(link.href)
        messages.error(request, "No approval link returned from PayPal.")
    except Exception as e:
        messages.error(request, f"PayPal error: {str(e)}")
    return redirect("order_detail", order_id=order.id)


@login_required
def paypal_success(request, order_id):
    order_id_paypal = request.GET.get("token") or request.GET.get("orderID")
    capture_request = OrdersCaptureRequest(order_id_paypal)
    try:
        response = paypal_client.execute(capture_request)
        order = get_object_or_404(Order, id=order_id, customer=request.user.customer)
        if response.result.status == "COMPLETED":
            if not PaymentDetails.objects.filter(order=order, provider="paypal", status="completed").exists():
                PaymentDetails.objects.create(order=order, amount=order.get_total_amount(), provider="paypal", status="completed")
            order.status = "paid"
            order.save()
            return redirect("success", order_id=order.id)
        else:
            messages.error(request, "Payment was not completed.")
    except Exception as e:
        messages.error(request, f"Error capturing payment: {str(e)}")
    return redirect("order_detail", order_id=order_id)


@login_required
def paypal_cancel(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer=request.user.customer)
    if not PaymentDetails.objects.filter(order=order, provider="paypal", status="cancelled").exists():
        PaymentDetails.objects.create(order=order, amount=order.get_total_amount(), provider="paypal", status="cancelled")
    order.status = "cancelled"
    order.save()
    messages.warning(request, "You cancelled the PayPal payment.")
    return redirect("order_detail", order_id=order.id)


#######################################################################################
# paystack payment integration call back
# @login_required
# def payment_callback(request):
#     reference = request.GET.get("reference")  # Paystack sends auto generated random number ?reference=xxxx

#     if not reference:
#         messages.error(request, "No payment reference found.")
#         return redirect("order_list")  # or any fallback URL

#     # Verify payment with Paystack API
#     response = verify_payment(reference)

#     if response.get("status") and response["data"]["status"] == "success":
#         try:
#             payment = CustomerPayment.objects.get(reference=reference)
#             payment.verified = True
#             payment.save()

#             messages.success(request, "Payment verified successfully")
#             return render(request, "order/success.html", {"payment": payment})
#         except CustomerPayment.DoesNotExist:
#             messages.error(request, "Payment record not found in system.")
#             return render(request, "order/failed.html")

#     # If failed
#     messages.error(request, "Payment verification failed ")
#     return render(request, "order/failed.html")


@login_required
def payment_callback(request):
    reference = request.GET.get("reference")

    if not reference:
        messages.error(request, "Invalid payment reference")
        return redirect("customer_dashboard")

    # Verify with Paystack
    response = verify_payment(reference)

    try:
        payment = CustomerPayment.objects.get(reference=reference)
    except CustomerPayment.DoesNotExist:
        messages.error(request, "Payment record not found")
        return redirect("customer_dashboard")

    if response.get("status") and response["data"]["status"] == "success":
        payment.status = "success"
        payment.save(update_fields=["status"])

        #  Mark order as paid if linked
        if hasattr(payment, "order"):
            payment.order.status = "paid"
            payment.order.save(update_fields=["status"])

        messages.success(request, "Payment completed successfully via Paystack ")
        return redirect("order_detail", order_id=payment.order.id if hasattr(payment, "order") else None)

    else:
        payment.status = "failed"
        payment.save(update_fields=["status"])
        messages.error(request, "Payment verification failed ")
        return redirect("order_detail", order_id=payment.order.id if hasattr(payment, "order") else None)


#######################################################################################




############################################################################ 
# Paystack webhook to handle async events

@csrf_exempt
@require_POST
def paystack_webhook(request):
    try:
        payload = json.loads(request.body)
        event = payload.get("event")

        if event == "charge.success":
            data = payload.get("data", {})
            reference = data.get("reference")

            if not reference:
                return JsonResponse({"status": "error", "message": "No reference"}, status=400)

            try:
                payment = CustomerPayment.objects.get(reference=reference)
            except CustomerPayment.DoesNotExist:
                return JsonResponse({"status": "error", "message": "Payment not found"}, status=404)

            # Mark success
            payment.status = "success"
            payment.save(update_fields=["status"])

            # Update order if attached
            if hasattr(payment, "order"):
                payment.order.status = "paid"
                payment.order.save(update_fields=["status"])

            return JsonResponse({"status": "success"})

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

    return JsonResponse({"status": "ignored"})