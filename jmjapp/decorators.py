# myapp/decorators.py

from django.shortcuts import redirect,render
from django.contrib.auth.decorators import login_required
from functools import wraps
from django.contrib import messages
from .models import SellerProfile


# i made a new update here

def seller_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if not hasattr(request.user, 'customer'):
            return render(request, 'errors/permission_denied.html', status=403)

        customer = request.user.customer

        # Try to get their SellerProfile
        seller_profile = SellerProfile.objects.filter(customer=customer).first()

        if not seller_profile:
            # No seller profile yet → send to Become Seller form
            messages.warning(request, "You need to apply to become a seller first.")
            return redirect('become_seller')

        if seller_profile.status != 'approved':
            # They have applied but not approved yet
            messages.info(request, "Your seller application is still pending for approval.")
            return render(request, 'errors/waiting_approval.html', status=403)

        return view_func(request, *args, **kwargs)

    return _wrapped_view


def seller_required(view_func):
    """
    Require the user to be an APPROVED seller.
    - Must have a Customer profile
    - Must have a SellerProfile
    - Must be approved
    """
    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if not hasattr(request.user, 'customer'):
            return render(request, 'errors/permission_denied.html', status=403)

        customer = request.user.customer
        seller_profile = SellerProfile.objects.filter(customer=customer).first()

        if not seller_profile:
            messages.warning(request, "You need to apply to become a seller first.")
            return redirect('become_seller')

        if seller_profile.status != 'approved':
            messages.info(request, "Your seller application is still pending for approval.")
            return render(request, 'errors/waiting_approval.html', status=403)

        return view_func(request, *args, **kwargs)

    return _wrapped_view



def seller_onboarding_required(view_func):
    """
    Require the user to have at least STARTED seller onboarding.
    - Must have a Customer profile
    - Must have a SellerProfile
    - Status can be 'pending', 'approved', or anything except missing
    """
    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if not hasattr(request.user, 'customer'):
            return render(request, 'errors/permission_denied.html', status=403)

        customer = request.user.customer
        seller_profile = SellerProfile.objects.filter(customer=customer).first()

        if not seller_profile:
            messages.warning(request, "You need to apply to become a seller first.")
            return redirect('become_seller')

        # At this point, they have at least applied
        return view_func(request, *args, **kwargs)

    return _wrapped_view