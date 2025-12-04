# # from multiprocessing import context

# from pickle import FALSE
# from django.db.models import Q
# from django.shortcuts import render, redirect, get_object_or_404  # type: ignore
# from .models import ProductCategory, Product,Customer
# from django.contrib.auth.decorators import login_required
# from .forms import NewProductForm
# from django.contrib import messages
# from django.db.models import Prefetch
# from jmjapp.decorators import seller_required
# from django.core.paginator import Paginator
# from django.http import Http404
# from django.http import JsonResponse
# from django.template.loader import render_to_string


# # =====================================================

# #Product listing with search and category filtering control
# def product_list(request, category_slug=None):
#     query = request.GET.get("q")
#     category = None
#     products = Product.objects.filter(is_available=True, is_sold=False).order_by("name")

#     # ---------------- Filtering ----------------
#     if category_slug:  # browsing a specific category
#         category = get_object_or_404(ProductCategory, slug=category_slug)
#         descendant_categories = category.get_all_descendants()
#         categories_to_include = [category] + descendant_categories
#         products = products.filter(category__in=categories_to_include)

#     elif query:  # searching
#         products = products.filter(
#             Q(name__icontains=query)
#             | Q(description__icontains=query)
#             | Q(category_name_icontains=query)
#             | Q(category_parentname_icontains=query)
#         )

#     # ---------------- Categories (Top-level with descendant products) ----------------
#     categories_with_products = []
#     top_categories_parent_categories = ProductCategory.objects.filter(parent=None).order_by("name")

#     for cat in top_categories_parent_categories:
#         descendants = cat.get_all_descendants()
#         categories_to_include = [cat] + descendants
#         products_qs = (
#             Product.objects.filter(category__in=categories_to_include, is_available=True)
#             .order_by("-id")[:6]  # limit per category for homepage display
#         )
#         categories_with_products.append({"category": cat, "products": products_qs})
    
    
#     # ---------------- Pagination for main product list ----------------
#     paginator = Paginator(products, 6)
#     page_number = request.GET.get("page")
#     page_obj = paginator.get_page(page_number)
    


#     context = {
        
#         "category": category,
#         "products": page_obj,  # main list (search/category results)
#         "categories_with_products": categories_with_products,  # for homepage display
#         "query": query,
#         "paginator": paginator,
#     }

#     return render(request, "product/product_list.html", context)

# # =====================================================
# #  AJAX LOAD MORE PRODUCTS PER CATEGORY control
# # =====================================================
# def load_more_products(request, category_slug):
#     offset = int(request.GET.get("offset", 0))
#     limit = 6  # how many products per load

#     category = get_object_or_404(ProductCategory, slug=category_slug)
#     descendants = category.get_all_descendants()
#     categories_to_include = [category] + descendants

#     products_qs = Product.objects.filter(
#         category__in=categories_to_include, is_available=True
#     ).order_by("-id")[offset:offset+limit]

#     html = render_to_string("partials/product_card_list.html", {"products": products_qs})
#     has_more = Product.objects.filter(category__in=categories_to_include).count() > offset + limit

#     return JsonResponse ({
#         "html": html,
#         "has_more": has_more
# })

# ########################################################################################
# # Show all top-level categories
# def category_list(request):
#     categories = ProductCategory.objects.filter(parent=None)
#     return render(request, "product/category_list.html", {
#         "categories": categories,
#     })

# #######################################################################################
# # Category detail shows its children + products
# def category_detail(request, category_slug):
#     category = get_object_or_404(ProductCategory, slug=category_slug)
#     subcategories = category.subcategories.all()

#     # include products in this category + all children
#     descendant_categories = category.get_all_descendants()
#     categories_to_include = [category] + descendant_categories
#     products = Product.objects.filter(category__in=categories_to_include, is_available=True).order_by ("name")

#     return render(request, "product/category.html", {
#         "category": category,
#         "subcategories": subcategories,
#         "products": products,
#     })


# #########################################################################################
# # Product detail  depth of category tree control

# def product_details(request, category_path, product_slug):
#     #  Split category path into individual slugs control
#     category_slugs = category_path.strip("/").split("/")

#     #  Traverse the hierarchy control like Phones_&_Tablets>Phone>Iphone>Ipone15
#     parent = None
#     category_obj = None
#     for slug in category_slugs:
#         category_obj = get_object_or_404(ProductCategory, slug=slug, parent=parent)
#         parent = category_obj

#     # Get the product under the resolved category control
#     product = get_object_or_404(Product, slug=product_slug, category=category_obj)

#     #  Related products conrol
#     related_products = Product.objects.filter(
#         category=category_obj,
#         is_sold=False,
#         is_available=True,
#         quantity__gt=0
#     ).exclude(pk=product.pk)[:6]

#     # Render template control
#     return render(request, "product/product_details.html", {
#         "product": product,
#         "related_products": related_products,
#         "category": category_obj,
#     })

# def store_list2(request):
#     """
#     Paginated 'Shop by Category' view like Jumia.
#     Each category shows one featured product (latest or random).
#     """

#     # Get all categories that have at least one product
#     categories_qs = (
#         ProductCategory.objects.prefetch_related(
#             Prefetch(
#                 "products",
#                 queryset=Product.objects.filter(is_available=True, is_sold=False)
#                 .order_by("-id")[:1],  # 1 product per category
#                 to_attr="one_product"
#             )
#         )
#         .exclude(name__iexact="Uncategorized")
#         .order_by("name")
#     )

#     # Filter out categories with no product
#     categories_with_products = [cat for cat in categories_qs if getattr(cat, "one_product", None)]

#     # Paginate categories (e.g., 6 per page)
#     paginator = Paginator(categories_with_products, 6)
#     page_number = request.GET.get("page")
#     page_obj = paginator.get_page(page_number)

#     context = {
#         "page_obj": page_obj,   # paginated categories
#         "paginator": paginator,
#     }
#     return render(request, "product/store_list2.html", context)

# # def product_details(request, category_path, product_slug):
# #     # Split the incoming category path into slugs
# #     category_slugs = category_path.strip("/").split("/")

# #     # Fetch the product
# #     product = get_object_or_404(Product, slug=product_slug)

# #     # Verify the product actually belongs to this full category path
# #     if product.category:
# #         if product.category.get_category_path() != category_slugs:
# #             raise Http404("Category path does not match product")

# #     # Related products (same category only)
# #     related_products = Product.objects.filter(
# #         category=product.category,
# #         is_sold=False,
# #         is_available=True,
# #         quantity__gt=0
# #     ).exclude(pk=product.pk)#[:6]

# #     return render(request, "product/product_details.html", {
# #         "product": product,
# #         "related_products": related_products,
# #     })


# ##############################################################################################
# # New view to show products grouped by category

# # def store_list2(request):
# #     # Fetch categories and prefetch their available products
# #     categories = ProductCategory.objects.prefetch_related(
        
# #         Prefetch(
# #             "subcategories__subcategories",  # prefetch grandchildren too
# #             queryset=ProductCategory.objects.all(),
# #         ),
        
# #         Prefetch(
# #             "products",
# #             queryset=Product.objects.filter(is_available=True, is_sold=False)
# #         )
# #     ).exclude(name__iexact="Uncategorized")  # skip Uncategorized if you want
# #     context = {
# #         "categories": categories,
# #     }
# #     return render(request, "product/store_list2.html", context)


# #############################################################################################
# # View to list products by category path (handles nested categories) contronl

# #----------------------------------------------------------------------------------------
# # Product list by nested category path control
# def product_list_by_category(request, category_path):
#     category_slugs = category_path.strip("/").split("/")
#     parent = None
#     category = None

#     # Walk through slugs to reach the final nested category
#     for slug in category_slugs:
#         category = get_object_or_404(ProductCategory, slug=slug, parent=parent)
#         parent = category

#     # Include this category + all descendants (children, grandchildren, etc.)
#     descendant_categories = category.get_all_descendants()
#     categories_to_include = [category] + descendant_categories

#     # Get all products for these categories
#     products_qs = Product.objects.filter(
#         category__in=categories_to_include,
#         is_available=True
#     ).order_by("-id")

#     #  Pagination
#     paginator = Paginator(products_qs, 6)
#     page_number = request.GET.get("page")
#     page_obj = paginator.get_page(page_number)

#     return render(request, "product/product_list.html", {
#         "category": category,
#         "products": page_obj,
#         "paginator": paginator,
#     })
# # -------------------------------------------------------------------------------------

    
    
# # ######################################################################
# @seller_required
# def add_new_product(request):
#     # Get the logged-in user's related Customer object
#     customer = get_object_or_404(Customer, user=request.user)

#     product_count = Product.objects.filter(seller=customer).count()

#     if request.method == 'POST':
#         form = NewProductForm(request.POST, request.FILES)
#         if form.is_valid():
#             product = form.save(commit=False)
#             product.seller = customer
#             product.save()
#             messages.success(request, "Product added successfully.")
#             return redirect('user_customer_dashboard')
#             #return redirect('product_details', product_pk=product.id)
#     else:
#         form = NewProductForm()

#     context = {
#         'form': form,
#         'title': 'Add New Product',
#         'customer': customer,
#         'product_count': product_count,
#     }
#     return render(request, 'product/add_new_product.html', context)


# @seller_required
# def edit_seller_product(request, slug):
#     customer = get_object_or_404(Customer, user=request.user)
#     product = get_object_or_404(Product, slug=slug, seller__user=request.user)
#     if request.method == 'POST':
#         form = NewProductForm(request.POST, request.FILES, instance=product)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Product updated succeccfully")
#             return redirect(product.get_absolute_url())
#         else:
#            messages.error(request, "Please correct the error below.")
#     else:
#         form = NewProductForm(instance=product)
#     context = {
#             'form': form,
#             'title':'Edit Product',
#             'product':product,
#             'customer':customer,
#         }    
#     return render(request , 'product/edit_seller_product.html', context)


# @seller_required
# def delete_seller_product(request, slug):
#     product = get_object_or_404(Product, slug=slug, seller__user=request.user)
    
#     if request.method == 'POST':
#         product.delete()
#         messages.success(request, "Product deleted successfully")
#         return redirect('user_customer_dashboard')
    
#     return render(request, 'product/delete_seller_product_confirm.html', {'product': product})


# from django.db.models import Q, Prefetch
# from django.shortcuts import render, redirect, get_object_or_404
# from django.core.paginator import Paginator
# from django.http import JsonResponse, Http404
# from django.template.loader import render_to_string
# from django.contrib import messages
# from .models import ProductCategory, Product, Customer
# from .forms import NewProductForm
# from jmjapp.decorators import seller_required


# # =====================================================
# # Product listing with search and category filtering
# def product_list(request, category_slug=None):
#     query = request.GET.get("q")
#     category = None
#     products = Product.objects.filter(is_available=True, is_sold=False).order_by("name")

#     # ---------------- Filtering ----------------
#     if category_slug:
#         category = get_object_or_404(ProductCategory, slug=category_slug)
#         descendants = category.get_all_descendants()
#         categories_to_include = [category] + descendants
#         products = products.filter(category__in=categories_to_include)

#     elif query:
#         products = products.filter(
#             Q(name__icontains=query)
#             | Q(description__icontains=query)
#             | Q(category__name__icontains=query)
#             | Q(category__parent__name__icontains=query)
#         )

#     # ---------------- Categories (Top-level with descendant products) ----------------
#     categories_with_products = []
#     top_categories = ProductCategory.objects.filter(parent=None).prefetch_related(
#         Prefetch(
#             "subcategories",
#             queryset=ProductCategory.objects.prefetch_related(
#                 Prefetch(
#                     "products",
#                     queryset=Product.objects.filter(is_available=True, is_sold=False)
#                 )
#             )
#         ),
#         Prefetch(
#             "products",
#             queryset=Product.objects.filter(is_available=True, is_sold=False)
#         )
#     ).order_by("name")

#     for cat in top_categories:
#         descendants = cat.get_all_descendants()
#         categories_to_include = [cat] + descendants
#         products_qs = Product.objects.filter(category__in=categories_to_include, is_available=True).order_by("-id")[:6]
#         categories_with_products.append({"category": cat, "products": products_qs})

#     # ---------------- Pagination ----------------
#     paginator = Paginator(products, 6)
#     page_number = request.GET.get("page")
#     page_obj = paginator.get_page(page_number)

#     context = {
#         "category": category,
#         "products": page_obj,
#         "categories_with_products": categories_with_products,
#         "query": query,
#         "paginator": paginator,
#     }
#     return render(request, "product/product_list.html", context)


# # =====================================================
# # AJAX Load More Products
# def load_more_products(request, category_slug):
#     offset = int(request.GET.get("offset", 0))
#     limit = 6

#     category = get_object_or_404(ProductCategory, slug=category_slug)
#     descendants = category.get_all_descendants()
#     categories_to_include = [category] + descendants

#     products_qs = Product.objects.filter(category__in=categories_to_include, is_available=True).order_by("-id")[offset:offset+limit]
#     html = render_to_string("partials/product_card_list.html", {"products": products_qs})
#     has_more = Product.objects.filter(category__in=categories_to_include).count() > offset + limit

#     return JsonResponse({"html": html, "has_more": has_more})


# # =====================================================
# # Show all top-level categories
# def category_list(request):
#     categories = ProductCategory.objects.filter(parent=None)
#     return render(request, "product/category_list.html", {"categories": categories})


# # =====================================================
# # Category detail with children and products
# def category_detail(request, category_slug):
#     category = get_object_or_404(ProductCategory, slug=category_slug)
#     subcategories = category.subcategories.all()
#     descendants = category.get_all_descendants()
#     categories_to_include = [category] + descendants
#     products = Product.objects.filter(category__in=categories_to_include, is_available=True).order_by("name")

#     return render(request, "product/category.html", {
#         "category": category,
#         "subcategories": subcategories,
#         "products": products,
#     })


# # =====================================================
# # Product detail with nested category path
# def product_details(request, category_path, product_slug):
#     category_slugs = category_path.strip("/").split("/")
#     parent = None
#     category_obj = None
#     for slug in category_slugs:
#         category_obj = get_object_or_404(ProductCategory, slug=slug, parent=parent)
#         parent = category_obj

#     product = get_object_or_404(Product, slug=product_slug, category=category_obj)
#     related_products = Product.objects.filter(
#         category=category_obj,
#         is_sold=False,
#         is_available=True,
#         quantity__gt=0
#     ).exclude(pk=product.pk)[:6]

#     return render(request, "product/product_details.html", {
#         "product": product,
#         "related_products": related_products,
#         "category": category_obj,
#     })


# # =====================================================
# # Paginated 'Shop by Category' (store_list2)
# def store_list2(request):
#     categories_qs = ProductCategory.objects.prefetch_related(
#         Prefetch(
#             "products",
#             queryset=Product.objects.filter(is_available=True, is_sold=False),
#             to_attr="one_product"
#         )
#     ).exclude(name__iexact="Uncategorized").order_by("name")

#     categories_with_products = [cat for cat in categories_qs if getattr(cat, "one_product", None)]

#     paginator = Paginator(categories_with_products, 6)
#     page_number = request.GET.get("page")
#     page_obj = paginator.get_page(page_number)

#     context = {
#         "page_obj": page_obj,
#         "paginator": paginator,
#     }
#     return render(request, "product/store_list2.html", context)


# # =====================================================
# # Product list by nested category path
# def product_list_by_category(request, category_path):
#     category_slugs = category_path.strip("/").split("/")
#     parent = None
#     category = None
#     for slug in category_slugs:
#         category = get_object_or_404(ProductCategory, slug=slug, parent=parent)
#         parent = category

#     descendants = category.get_all_descendants()
#     categories_to_include = [category] + descendants
#     products_qs = Product.objects.filter(category__in=categories_to_include, is_available=True).order_by("-id")

#     paginator = Paginator(products_qs, 6)
#     page_number = request.GET.get("page")
#     page_obj = paginator.get_page(page_number)

#     return render(request, "product/product_list.html", {
#         "category": category,
#         "products": page_obj,
#         "paginator": paginator,
#     })


# # =====================================================
# # Seller product management
# @seller_required
# def add_new_product(request):
#     customer = get_object_or_404(Customer, user=request.user)
#     product_count = Product.objects.filter(seller=customer).count()

#     if request.method == 'POST':
#         form = NewProductForm(request.POST, request.FILES)
#         if form.is_valid():
#             product = form.save(commit=False)
#             product.seller = customer
#             product.save()
#             messages.success(request, "Product added successfully.")
#             return redirect('user_customer_dashboard')
#     else:
#         form = NewProductForm()

#     return render(request, 'product/add_new_product.html', {
#         'form': form,
#         'title': 'Add New Product',
#         'customer': customer,
#         'product_count': product_count,
#     })


# @seller_required
# def edit_seller_product(request, slug):
#     customer = get_object_or_404(Customer, user=request.user)
#     product = get_object_or_404(Product, slug=slug, seller__user=request.user)

#     if request.method == 'POST':
#         form = NewProductForm(request.POST, request.FILES, instance=product)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Product updated successfully.")
#             return redirect(product.get_absolute_url())
#         else:
#             messages.error(request, "Please correct the error below.")
#     else:
#         form = NewProductForm(instance=product)

#     return render(request, 'product/edit_seller_product.html', {
#         'form': form,
#         'title': 'Edit Product',
#         'product': product,
#         'customer': customer,
#     })


# @seller_required
# def delete_seller_product(request, slug):
#     product = get_object_or_404(Product, slug=slug, seller__user=request.user)

#     if request.method == 'POST':
#         product.delete()
#         messages.success(request, "Product deleted successfully")
#         return redirect('user_customer_dashboard')

#     return render(request, 'product/delete_seller_product_confirm.html', {'product': product})

# from multiprocessing import context

from pickle import FALSE
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404  # type: ignore
from .models import ProductCategory, Product,Customer
from django.contrib.auth.decorators import login_required
from .forms import NewProductForm
from django.contrib import messages
from django.db.models import Prefetch
from jmjapp.decorators import seller_required
from django.core.paginator import Paginator
from django.http import Http404
from django.http import JsonResponse
from django.template.loader import render_to_string


#---------------------------------------------------------------------------------

#Product listing with search and category filtering control
def product_list(request, category_slug=None):
    query = request.GET.get("q")
    category = None
    products = Product.objects.filter(is_available=True, is_sold=False).order_by("name")

    # ---------------- Filtering ----------------
    if category_slug:  # browsing a specific category
        category = get_object_or_404(ProductCategory, slug=category_slug)
        descendant_categories = category.get_all_descendants()
        categories_to_include = [category] + descendant_categories
        products = products.filter(category__in=categories_to_include)

    elif query:  # searching
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
            | Q(category__parent__name__icontains=query)
        )

    # ---------------- Categories (Top-level with descendant products) ----------------
    categories_with_products = []
    top_categories_parent_categories = ProductCategory.objects.filter(parent=None).order_by("name")

    for cat in top_categories_parent_categories:
        descendants = cat.get_all_descendants()
        categories_to_include = [cat] + descendants
        products_qs = (
            Product.objects.filter(category__in=categories_to_include, is_available=True)
            .order_by("-id")[:6]  # limit per category for homepage display
        )
        categories_with_products.append({"category": cat, "products": products_qs})
    
    
    # ---------------- Pagination for main product list ----------------
    paginator = Paginator(products, 6)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    
    
    

    context = {
        
        "category": category,
        "products": page_obj,  # main list (search/category results)
        "categories_with_products": categories_with_products,  # for homepage display
        "query": query,
        "paginator": paginator,
    }

    return render(request, "product/product_list.html", context)

# =====================================================
#  AJAX LOAD MORE PRODUCTS PER CATEGORY control
# =====================================================
def load_more_products(request, category_slug):
    offset = int(request.GET.get("offset", 0))
    limit = 6  # how many products per load

    category = get_object_or_404(ProductCategory, slug=category_slug)
    descendants = category.get_all_descendants()
    categories_to_include = [category] + descendants

    products_qs = Product.objects.filter(
        category__in=categories_to_include, is_available=True
    ).order_by("-id")[offset:offset+limit]

    html = render_to_string("partials/product_card_list.html", {"products": products_qs})
    has_more = Product.objects.filter(category__in=categories_to_include).count() > offset + limit

    return JsonResponse({
        "html": html,
        "has_more": has_more
    })

#------------------------------------------------------------------------------------
# Show all top-level categories
def category_list(request):
    categories = ProductCategory.objects.filter(parent=None)
    return render(request, "product/category_list.html", {
        "categories": categories,
    })

# ----------------------------------------------------------------------------------
#Category detail shows its children + products
def category_detail(request, category_slug):
    category = get_object_or_404(ProductCategory, slug=category_slug)
    subcategories = category.subcategories.all()

    # include products in this category + all children
    descendant_categories = category.get_all_descendants()
    categories_to_include = [category] + descendant_categories
    products = Product.objects.filter(category__in=categories_to_include,is_available=True).order_by('name')

    return render(request, "product/category.html", {
        "category": category,
        "subcategories": subcategories,
        "products": products,
    })


# -----------------------------------------------------------------------------------
# Product detail  depth of category tree control

def product_details(request, category_path, product_slug):
    #  Split category path into individual slugs control
    category_slugs = category_path.strip("/").split("/")

    #  Traverse the hierarchy control like Phones_&_Tablets>Phone>Iphone>Ipone15
    parent = None
    category_obj = None
    for slug in category_slugs:
        category_obj = get_object_or_404(ProductCategory, slug=slug, parent=parent)
        parent = category_obj

    # Get the product under the resolved category control
    product = get_object_or_404(Product, slug=product_slug, category=category_obj)

    #  Related products conrol
    related_products = Product.objects.filter(
        category=category_obj,
        is_sold=False,
        is_available=True,
        quantity__gt=0
    ).exclude(pk=product.pk)[:6]

    # Render template control
    return render(request, "product/product_details.html", {
        "product": product,
        "related_products": related_products,
        "category": category_obj,
    })

# ----------------------------------------------------------------------------------------
def store_list2(request):
    """
    Paginated 'Shop by Category' view like Jumia.
    Each category shows one featured product (latest or random).
    """

    # Get all categories that have at least one product
    categories_qs = (
        ProductCategory.objects.prefetch_related(
            Prefetch(
                "products",
                queryset=Product.objects.filter(is_available=True, is_sold=False)
                .order_by("-id")[:1],  # 1 product per category
                to_attr="one_product"
            )
        )
        .exclude(name__iexact="Uncategorized")
        .order_by("name")
    )

    # Filter out categories with no product
    categories_with_products = [cat for cat in categories_qs if getattr(cat, "one_product", None)]

    # Paginate categories (e.g., 6 per page)
    paginator = Paginator(categories_with_products, 6)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,   # paginated categories
        "paginator": paginator,
    }
    return render(request, "product/store_list2.html", context)



# #----------------------------------------------------------------------------------------
# # Product list by nested category path control
# def product_list_by_category(request, category_path):
#     category_slugs = category_path.strip("/").split("/")
#     parent = None
#     category = None

#     # Walk through slugs to reach the final nested category
#     for slug in category_slugs:
#         category = get_object_or_404(ProductCategory, slug=slug, parent=parent)
#         parent = category

#     # Include this category + all descendants (children, grandchildren, etc.)
#     descendant_categories = category.get_all_descendants()
#     categories_to_include = [category] + descendant_categories

#     # Get all products for these categories
#     products_qs = Product.objects.filter(
#         category__in=categories_to_include,
#         is_available=True
#     ).order_by("-id")

#     #  Pagination
#     paginator = Paginator(products_qs, 6)
#     page_number = request.GET.get("page")
#     page_obj = paginator.get_page(page_number)

#     return render(request, "product/product_list.html", {
#         "category": category,
#         "products": page_obj,
#         "paginator": paginator,
#     })

#----------------------------------------------------------------------------------------
# Product list by nested category path control
def product_list_by_category(request, category_path):
    category_slugs = category_path.strip("/").split("/")
    parent = None
    category = None

    # Walk through slugs to reach the final nested category
    for slug in category_slugs:
        category = get_object_or_404(ProductCategory, slug=slug, parent=parent)
        parent = category

    # Include this category + all descendants (children, grandchildren, etc.)
    descendant_categories = category.get_all_descendants()
    categories_to_include = [category] + descendant_categories

    # Get all products for these categories
    products_qs = Product.objects.filter(
        category__in=categories_to_include,
        is_available=True
    ).order_by("-id")

    #  Pagination
    paginator = Paginator(products_qs, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "product/product_list.html", {
        "category": category,
        "products": page_obj,
        "paginator": paginator,
    })
# -------------------------------------------------------------------------------------
# -------------------------------------------------------------------------------------
@seller_required
def add_new_product(request):
    # Get the logged-in user's related Customer object
    customer = get_object_or_404(Customer, user=request.user)

    product_count = Product.objects.filter(seller=customer).count()

    if request.method == 'POST':
        form = NewProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = customer
            product.save()
            messages.success(request, "Product added successfully.")
            return redirect('user_customer_dashboard')
            #return redirect('product_details', product_pk=product.id)
    else:
        form = NewProductForm()

    context = {
        'form': form,
        'title': 'Add New Product',
        'customer': customer,
        'product_count': product_count,
    }
    return render(request, 'product/add_new_product.html', context)


@seller_required
def edit_seller_product(request, slug):
    customer = get_object_or_404(Customer, user=request.user)
    product = get_object_or_404(Product, slug=slug, seller__user=request.user)
    if request.method == 'POST':
        form = NewProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated succeccfully")
            return redirect(product.get_absolute_url())
        else:
           messages.error(request, "Please correct the error below.")
    else:
        form = NewProductForm(instance=product)
    context = {
            'form': form,
            'title':'Edit Product',
            'product':product,
            'customer':customer,
        }    
    return render(request , 'product/edit_seller_product.html', context)


@seller_required
def delete_seller_product(request, slug):
    product = get_object_or_404(Product, slug=slug, seller__user=request.user)
    
    if request.method == 'POST':
        product.delete()
        messages.success(request, "Product deleted successfully")
        return redirect('user_customer_dashboard')
    
    return render(request, 'product/delete_seller_product_confirm.html', {'product': product})




