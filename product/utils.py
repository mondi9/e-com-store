# # # AI Categorizer
# from openai import OpenAI
# from decouple import config
# from django.core.cache import cache
# import time




# # # Initialize OpenAI client
# client = OpenAI(api_key=config("OPENAI_API_KEY"))


# # ---------- Helper: Retry Logic ----------
# def safe_openai_call(func, *args, retries=3, delay=2, **kwargs):
#     """
#     Safely call OpenAI API with retries if there is a temporary error (e.g., rate limits).
#     """
#     for i in range(retries):
#         try:
#             return func(*args, **kwargs)
#         except Exception as e:
#             print(f"⚠ OpenAI call failed ({i+1}/{retries}): {e}")
#             time.sleep(delay)
#     return None


# # ---------- Helper: Cached Category Fetch ----------
# def get_cached_categories():
#     """
#     Fetch and cache all product category names for 5 minutes.
#     This helps the AI match to existing categories instead of creating random ones.
#     """
#     categories = cache.get("product_categories")
#     if not categories:
#         from product.models import ProductCategory
#         categories = list(ProductCategory.objects.values_list("name", flat=True))
#         cache.set("product_categories", categories, timeout=300)  # 5 minutes
#     return categories


# # ---------- AI Categorizer ----------
# def get_product_category(name: str, description: str) -> str:
#     """
#     Use OpenAI to classify a product into an existing category path.
#     Example output: "3D Models > Characters > Human Models"
#     """
#     categories = get_cached_categories()
#     category_list = " | ".join(categories)

#     prompt = f"""
#     Classify this product into one of the existing category paths.

#     Product:
#     - Name: {name}
#     - Description: {description}

#     Categories to choose from:
#     {category_list}

#     Rules:
#     - Respond only with the category path(s) using the " > " separator.
#     - Example output: "Electronics > TVs & Audio > Smart TVs"
#     - If the product matches only a parent category, return just that.
#     - If a product does not fit any known category, reply exactly: "Uncategorized".
#     - Do not include explanations, confidence scores, or extra text.
#     """

#     response = safe_openai_call(
#         client.chat.completions.create,
#         model="gpt-4o-mini",
#         messages=[
#             {"role": "system", "content": "You are a product categorization assistant. Respond with category path only."},
#             {"role": "user", "content": prompt},
#         ],
#         max_tokens=50,
#         temperature=0  # strict classification, no creativity
#     )

#     if response and response.choices:
#         category_path = response.choices[0].message.content.strip()
#         # Normalize any accidental trailing punctuation/spaces
#         category_path = category_path.replace("  ", " ").strip(" .,-")
#         return category_path

#     return "Uncategorized"


# # ---------- AI Description Generator ----------
# def generate_product_description(product_name, product_category, product_features=None):
#     """
#     Generate a short, professional product description using OpenAI.
#     Fallback if AI fails ensures product creation doesn't break.
#     """
#     features_text = ""
#     if product_features:
#         features_text = " Key features: " + ", ".join(product_features) + "."

#     prompt = (
#         f"Write a professional, engaging, and concise product description "
#         f"for a {product_category} named '{product_name}'.{features_text} "
#         "Make it sound appealing for an e-commerce product page."
#     )

#     response = safe_openai_call(
#         client.chat.completions.create,
#         model="gpt-4o-mini",
#         messages=[
#             {"role": "system", "content": "You are a helpful assistant that writes attractive product descriptions."},
#             {"role": "user", "content": prompt},
#         ],
#         temperature=0.7,
#         max_tokens=150,
#     )

#     if response and response.choices:
#         response.choices[0].message.content.strip()
    
#     # Extra safeguard: truncate if it's too long
#         if len(description.split()) > 50:
#             description = " ".join(description.split()[:50]) + "..."
#         return description

#     # Fallback if AI fails
#     return f"{product_name} is a high-quality {product_category} designed for everyday use."

from openai import OpenAI
from decouple import config
from django.core.cache import cache
import time




# # Initialize OpenAI client
client = OpenAI(api_key=config("OPENAI_API_KEY"))


# ---------- Helper: Retry Logic ----------
def safe_openai_call(func, *args, retries=3, delay=2, **kwargs):
    """
    Safely call OpenAI API with retries if there is a temporary error (e.g., rate limits).
    """
    for i in range(retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            print(f"⚠ OpenAI call failed ({i+1}/{retries}): {e}")
            time.sleep(delay)
    return None


# ---------- Helper: Cached Category Fetch ----------
def get_cached_categories():
    """
    Fetch and cache all product category names for 5 minutes.
    This helps the AI match to existing categories instead of creating random ones.
    """
    categories = cache.get("product_categories")
    if not categories:
        from product.models import ProductCategory
        categories = list(ProductCategory.objects.values_list("name", flat=True))
        cache.set("product_categories", categories, timeout=300)  # 5 minutes
    return categories


# ---------- AI Categorizer ----------
def get_product_category(name: str, description: str) -> str:
    """
    Use OpenAI to classify a product into an existing category path.
    Example output: "3D Models > Characters > Human Models"
    """
    categories = get_cached_categories()
    category_list = " | ".join(categories)

    prompt = f"""
    Classify this product into one of the existing category paths.

    Product:
    - Name: {name}
    - Description: {description}

    Categories to choose from:
    {category_list}

    Rules:
    - Respond only with the category path(s) using the " > " separator.
    - Example output: "Electronics > TVs & Audio > Smart TVs"
    - If the product matches only a parent category, return just that.
    - If a product does not fit any known category, reply exactly: "Uncategorized".
    - Do not include explanations, confidence scores, or extra text.
    """

    response = safe_openai_call(
        client.chat.completions.create,
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a product categorization assistant. Respond with category path only."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=50,
        temperature=0  # strict classification, no creativity
    )

    if response and response.choices:
        category_path = response.choices[0].message.content.strip()
        # Normalize any accidental trailing punctuation/spaces
        category_path = category_path.replace("  ", " ").strip(" .,-")
        return category_path

    return "Uncategorized"


# ---------- AI Description Generator ----------

def generate_product_description(product_name, product_category, product_features=None):
    """
    Generate a short, professional product description using OpenAI.
    Ensures brevity and clarity (ideal for product cards or detail pages).
    """
    features_text = ""
    if product_features:
        features_text = " Key features: " + ", ".join(product_features) + "."

    prompt = (
        f"Write a very short, clear, and engaging product description "
        f"for a {product_category} named '{product_name}'.{features_text} "
        "Keep it under 50 words. Make it suitable for an e-commerce product card."
    )

    response = safe_openai_call(
        client.chat.completions.create,
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that writes concise, catchy product descriptions."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.6,  # less creativity = more consistent tone
        max_tokens=80,    # shorter output limit
    )

    if response and response.choices:
        description = response.choices[0].message.content.strip()

        # Extra safeguard: truncate if it's too long
        if len(description.split()) > 50:
            description = " ".join(description.split()[:50]) + "..."
        return description

    # Fallback if AI fails
    return f"{product_name} is a reliable {product_category} perfect for everyday use."