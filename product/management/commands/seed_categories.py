from django.core.management.base import BaseCommand
from django.utils.text import slugify
from product.models import ProductCategory

class Command(BaseCommand):
    help = "Seed 3-level categories (like Jumia), keeping Computing and Phones separate from Electronics."

    def handle(self, *args, **options):
        categories = {
            "Electronics": {
                "TVs & Audio": ["Smart TVs", "Home Theatres", "Speakers"],
            },
            "Fashion": {
                "Men's Fashion": ["T-Shirts", "Jeans", "Shoes"],
                "Women's Fashion": ["Dresses", "Handbags", "Heels"],
                "Watches & Jewellery": ["Watches", "Necklaces", "Earrings"],
            },
            "Home & Kitchen": {
                "Appliances": ["Refrigerators", "Microwaves", "Blenders"],
                "Furniture": ["Sofas", "Beds", "Wardrobes"],
                "Cookware": ["Pots & Pans", "Utensils", "Storage"],
            },
            "Beauty & Health": {
                "Makeup": ["Face", "Eyes", "Lips"],
                "Skincare": ["Moisturizers", "Cleansers", "Sunscreens"],
                "Health Care": ["Vitamins", "Supplements", "Medical Devices"],
            },
            "Sports & Fitness": {
                "Sportswear": ["Tops", "Tracksuits", "Footwear"],
                "Fitness Equipment": ["Treadmills", "Weights", "Yoga Mats"],
            },
            "Supermarket": {
                "Groceries": ["Cereals", "Snacks", "Canned Food"],
                "Beverages": ["Water", "Juices", "Soda"],
            },
            "Toys & Baby": {
                "Toys": ["Educational Toys", "Action Figures", "Outdoor Play"],
                "Baby Care": ["Diapers", "Feeding", "Baby Clothing"],
            },
            "Automotive": {
                "Car Accessories": ["Tyres", "Car Electronics", "Oils & Fluids"],
                "Motorcycle Accessories": ["Helmets", "Gloves", "Motor Oils"],
            },
            "Books & Stationery": {
                "Books": ["Educational", "Novels", "Comics"],
                "Office Supplies": ["Pens", "Notebooks", "Folders"],
            },
            "Gaming": {
                "Consoles": ["PlayStation", "Xbox", "Nintendo"],
                "Video Games": ["Action", "Adventure", "Sports Games"],
            },
            "3D Models": {
                "Characters": ["Human Models", "Cartoon Models"],
            },
            # Top level standalone categories
            "Phones & Tablets": {
                "Phones": ["Smartphones", "Tablets", "Phone Accessories"],
            },
            "Computing": {
                "Computers": ["Laptops", "Desktops", "Computer Accessories"],
            },
        }

        self.stdout.write(self.style.WARNING("⚠ Deleting all existing ProductCategory entries..."))
        ProductCategory.objects.all().delete()

        # 🔹 Create hierarchical categories (Top level → Sub → Child)
        for parent_name, subcats in categories.items():
            parent_cat = self.create_category(parent_name)
            for sub_name, third_level in subcats.items():
                sub_cat = self.create_category(sub_name, parent_cat)
                for child_name in third_level:
                    self.create_category(child_name, sub_cat)

        self.stdout.write(self.style.SUCCESS(
            "✅ Categories seeded successfully! 'Computing' and 'Phones & Tablets' are separate from 'Electronics'."
        ))

    def create_category(self, name, parent=None):
        slug = self.generate_unique_slug(name, parent)
        category, _ = ProductCategory.objects.get_or_create(
            name=name,
            parent=parent,
            defaults={"slug": slug}
        )
        return category

    def generate_unique_slug(self, name, parent):
        """
        Ensure slug is unique under the same parent.
        """
        base_slug = slugify(name)
        slug = base_slug
        counter = 1
        while ProductCategory.objects.filter(slug=slug, parent=parent).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug