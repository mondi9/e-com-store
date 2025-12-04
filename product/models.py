# Description: This file contains the models for the application.
from os import name
from django.db import models 
from PIL import Image  # Python Imaging Library for image processing
from django.utils.text import slugify
from jmjapp.models import Customer
from imagekit.models import ImageSpecField  # Image processing library for Django
from imagekit.processors import ResizeToFill  # Image processing library for Django
from django.urls import reverse
from order.utils import generate_unique_slug
from .utils import generate_product_description

# Product Category with multi-level hierarchy
class ProductCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField()
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subcategories"
    )

    class Meta:
        verbose_name_plural = "Product Categories"
        constraints = [
            models.UniqueConstraint(
                fields=['slug', 'parent'],
                name='unique_slug_per_parent'
            )
        ]

    # ✅ FIXED: should be __str__, not _str_
    def __str__(self):
        return self.name

    # Recursive children fetch
    def get_all_descendants(self):
        descendants = []
        for child in self.subcategories.all():
            descendants.append(child)
            descendants.extend(child.get_all_descendants())
        return descendants

    # Auto-generate unique slug under the same parent
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while ProductCategory.objects.filter(slug=slug, parent=self.parent).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug

        super().save(*args, **kwargs)

    def get_category_path(self):
        """
        Returns the full category path as a list of slugs,
        from root to this category.
        Example: ['electronics', 'computers', 'laptops']
        """
        path = [self.slug]
        parent = self.parent
        while parent:
            path.insert(0, parent.slug)
            parent = parent.parent
        return path

    def get_absolute_url(self):
        category_path = "/".join(self.get_category_path())
        # ✅ FIXED: no stray invisible character — make sure it’s a clean reverse call
        return reverse("product_list_by_category", kwargs={"category_path": category_path})

class Product(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=200, db_index=True, unique=True, blank=True)
    category = models.ForeignKey(
        ProductCategory,
        related_name="products",
        on_delete=models.SET_NULL,
        # default=ProductCategory.get_default_category,
        null=True,
        blank=True
    )
    seller = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='products')
    created_date = models.DateTimeField(auto_now_add=True)
    description = models.TextField(max_length=250, default='', blank=True, null=True) 
    features = models.TextField(blank=True, null=True)  
    price = models.DecimalField(default=0.00, decimal_places=2, max_digits=10)    
    quantity = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to='product_images/')
    is_sold = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    date_update = models.DateTimeField(auto_now=True, null=True, blank=True)

    thumbnail = ImageSpecField(
        source='image',
        processors=[ResizeToFill(250, 250)],
        format='JPEG',
        options={'quality': 85}
    )
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug

        # if not self.category:
        #     self.category = ProductCategory.objects.get_or_create(
        #         name="Uncategorized", slug="uncategorized"
        #     )[0]
            
       # Auto categorize if category not set or entered fallback to default
        if not self.category:
            from product.signals import get_product_category
            cat_name = get_product_category(self.name, self.description or "")

            # if AI returns nothing, fallback to "Uncategorized"
            if not cat_name or cat_name.lower() == "uncategorized":
                category, created = ProductCategory.objects.get_or_create(
                    name="Uncategorized", slug="uncategorized"
                )
            else:
                category, created = ProductCategory.objects.get_or_create(
                    name=cat_name, slug=slugify(cat_name)
                )

            self.category = category
        # If not product description auto generate it
        if not self.description:
            features_list = self.features.split(",") if self.features else []
            self.description = generate_product_description(self.name, self.category, features_list)

        super().save(*args, **kwargs)

        # Resize image if too large
        if self.image:
            img = Image.open(self.image.path)
            if img.height > 300 or img.width > 300:
                img.thumbnail((200, 200))
                img.save(self.image.path)


    def __str__(self):
        return self.name

    def get_absolute_url(self):
        if self.category:
            category_path = "/".join(self.category.get_category_path())
        else:
            category_path = "uncategorized"

        return reverse("product_details",
            kwargs={
                "category_path": category_path,
                "product_slug": self.slug,
            }
        )


    class Meta:
        db_table = 'product'
        ordering = ['-name']
        verbose_name_plural = 'Products'
        verbose_name = 'Product'


# product inventory to know which product is available  
class Inventory(models.Model):
    product = models.ForeignKey(Product, related_name='inventory', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=0)
    added_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    deleted_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=100, choices=[
        ('in_stock', 'In Stock'),
        ('out_of_stock', 'Out of Stock'),
        ('discontinued', 'Discontinued')
    ], default='in_stock')
    
    class Meta:
        db_table = 'inventory'
        ordering = ['-added_date']
        verbose_name_plural = 'inventories'
        verbose_name = 'Inventory'
        
    def __str__(self):
        return f'Inventory for {self.product.name}'


# adding discount to some product for promo
class Discount(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    active = models.BooleanField(default=True)
    product = models.ManyToManyField(Product, related_name='discounts') 
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    
    def __str__(self):
        return self.name
    
    class Meta:
        db_table = 'discount'
        ordering = ['-start_date']
        verbose_name_plural = 'discounts'
        verbose_name = 'Discount'