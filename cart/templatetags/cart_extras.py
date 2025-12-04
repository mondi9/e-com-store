from django import template
# This file contains custom template tags and filters for the cart app.
# jimoj_project/cart/templatetags/cart_extras.py


register = template.Library()

@register.filter
def multiply(value, arg):
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0