from django.db.models.signals import post_save, post_delete, pre_save, post_migrate
from django.dispatch import receiver
from django.core.cache import cache
from django.utils.text import slugify
from django.db import IntegrityError
from product.models import ProductCategory, Product
from .utils import get_product_category


# ---------------------------------------------------------
#  Clear cache whenever categories or products change
# ---------------------------------------------------------
@receiver([post_save, post_delete], sender=ProductCategory)
@receiver([post_save, post_delete], sender=Product)
def clear_category_cache(sender, **kwargs):
    cache.delete("category_menu")


# ---------------------------------------------------------
#  Ensure default Uncategorized category exists after migrations
# ---------------------------------------------------------
@receiver(post_migrate)
def create_default_category(sender, **kwargs):
    if ProductCategory.objects.filter(slug="uncategorized").exists():
        return
    ProductCategory.objects.get_or_create(
        name="Uncategorized",
        slug="uncategorized",
        parent=None
    )


# ---------------------------------------------------------
# 🧠 Auto Categorization Signal
# ---------------------------------------------------------
@receiver(pre_save, sender=Product)
def auto_categorize_product(sender, instance, **kwargs):
    """
    Automatically categorize product based on AI or rules.
    Example category string: "3D Models > Characters > Human Models"
    Resulting URL: /product/p/3d-models/characters/human-models/<slug>/
    """
    # If product already has a category manually assigned, skip AI
    if instance.category and instance.category.name != "Uncategorized":
        return

    result = get_product_category(instance.name, instance.description)

    if result and ">" in result:
        categories = [c.strip() for c in result.split(">")]

        parent = None
        last_cat = None
        for cat_name in categories:
            slug = slugify(cat_name)

            # Handle slug uniqueness per parent
            last_cat, created = ProductCategory.objects.get_or_create(
                slug=slug,
                parent=parent,
                defaults={"name": cat_name, "parent": parent},
            )

            # If a category with same slug exists but under different parent,
            # we need to create a unique one.
            if not created and last_cat.parent != parent:
                unique_slug = f"{slug}-{ProductCategory.objects.filter(slug=slug, parent=parent).count() + 1}"
                last_cat, _ = ProductCategory.objects.get_or_create(
                    slug=unique_slug,
                    parent=parent,
                    defaults={"name": cat_name, "parent": parent},
                )

            parent = last_cat

        instance.category = last_cat

    else:
        #  fallback to Uncategorized
        uncategorized, _ = ProductCategory.objects.get_or_create(
            name="Uncategorized",
            slug="uncategorized",
            parent=None
        )
        instance.category=uncategorized