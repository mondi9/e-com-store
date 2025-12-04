from django.contrib import admin
from .models import ProductCategory, Product, Inventory,Discount
from .utils import generate_product_description
from django.utils.text import slugify
from .signals import get_product_category

# Register your models here.

# -----------------------------------------------------------------------------------------------------
# ProductCategory Admin customization control
#-----------------------------------------------------------------------------------------------------

class ProductCategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}  # slug auto-fills from name
    list_display = ("name", "slug")
    
admin.site.register(ProductCategory, ProductCategoryAdmin)

# -----------------------------------------------------------------------------------------------------
# Product Admin customization control
# -----------------------------------------------------------------------------------------------------
class ProductAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    list_display = ("name", "slug", "category", "description", "is_available", "is_sold", "quantity")

    def save_model(self, request, my_obj, form, change):
        """
        Automatically fill missing fields like category and description
        when saving a product in the admin.
        """

        # Auto-assign category if missing control
        if not my_obj.category:
            category_name = get_product_category(my_obj.name, my_obj.description or "")

            # Try to find existing category control
            category = ProductCategory.objects.filter(name__iexact=category_name).first()

            if not category:
                # Fallback to "Uncategorized" instead of creating random ones control
                category, _ = ProductCategory.objects.get_or_create(
                    name="Uncategorized", slug="uncategorized", parent=None
                )

            my_obj.category = category

        # 🪄 Auto-generate description if missing control
        if not my_obj.description:
            features_list = my_obj.features.split(",") if my_obj.features else []
            my_obj.description = generate_product_description(
                my_obj.name, my_obj.category, features_list
            )

        super().save_model(request, my_obj, form, change)


admin.site.register(Product, ProductAdmin)


admin.site.register(Inventory)
admin.site.register(Discount)