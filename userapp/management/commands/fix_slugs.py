# from django.core.management.base import BaseCommand
# from django.utils.text import slugify
# from product.models import ProductCategory, Product

# class Command(BaseCommand):
#     help = "Fix duplicate or missing slugs in ProductCategory and Product models"

#     def handle(self, *args, **kwargs):
#         self.stdout.write(self.style.WARNING("Starting slug cleanup..."))

#         # Fix ProductCategory slugs
#         seen_slugs = set()
#         for cat in ProductCategory.objects.all():
#             base_slug = slugify(cat.name) if cat.name else "category"
#             slug = base_slug
#             counter = 1

#             # Ensure uniqueness
#             while slug in seen_slugs or ProductCategory.objects.filter(slug=slug).exclude(pk=cat.pk).exists():
#                 slug = f"{base_slug}-{counter}"
#                 counter += 1

#             cat.slug = slug
#             cat.save()
#             seen_slugs.add(slug)

#         self.stdout.write(self.style.SUCCESS("Fixed ProductCategory slugs!"))

#         # Fix Product slugs
#         seen_slugs = set()
#         for prod in Product.objects.all():
#             base_slug = slugify(prod.name) if prod.name else "product"
#             slug = base_slug
#             counter = 1

#             # Ensure uniqueness
#             while slug in seen_slugs or Product.objects.filter(slug=slug).exclude(pk=prod.pk).exists():
#                 slug = f"{base_slug}-{counter}"
#                 counter += 1

#             prod.slug = slug
#             prod.save()
#             seen_slugs.add(slug)

#         self.stdout.write(self.style.SUCCESS(" Fixed Product slugs!"))
#         self.stdout.write(self.style.SUCCESS(" Slug cleanup complete."))