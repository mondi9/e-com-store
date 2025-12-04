from django import template
from django.db.models import Prefetch
from django.core.cache import cache
from product.models import ProductCategory, Product

register = template.Library()


@register.inclusion_tag("partials/category_menu.html", takes_context=True)
def category_menu(context):
    """
    Build and cache the full category menu (top-level categories + subcategories + products).
    Optimized with Prefetch to reduce queries.
    """
    cache_key = "category_menu_data"
    categories = cache.get(cache_key)

    if categories is None:
        print("⚙️ Building category menu and caching it...")  # optional debug

        # Fetch only available and unsold products
        product_qs = Product.objects.filter(is_available=True, is_sold=False).order_by("name")

        # Prefetch subcategories and their products recursively
        categories = (
            ProductCategory.objects.filter(parent__isnull=True)
            .exclude(name__iexact="Uncategorized")
            .prefetch_related(
                Prefetch("subcategories", queryset=ProductCategory.objects.all().prefetch_related("products")),
                Prefetch("products", queryset=product_qs),
            )
            .order_by("name")
        )

        # Cache result for 6 hours (21600 seconds)
        cache.set(cache_key, categories, 21600)

    return {"categories": categories, "request": context["request"]}


@register.inclusion_tag("partials/category_node.html", takes_context=True)
def render_category_node(context, category):
    """
    Recursively render each category node and its subcategories/products.
    """
    return {"category": category, "request": context["request"]}
